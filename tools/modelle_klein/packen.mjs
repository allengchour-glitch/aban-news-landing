// Kleine Kopien der 3D-Modelle für die Auslieferung (siehe README.md daneben).
// Aufruf: node tools/modelle_klein/packen.mjs _site
// Schreibt <site>/models/klein/*.glb und hängt an <site>/js/vendor/GLTFLoader.js
// die Liste, den Entpacker und den Umweg an. Die Originale bleiben unverändert liegen.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {Worker, isMainThread, parentPort, workerData} from 'node:worker_threads';

const HIER = path.dirname(fileURLToPath(import.meta.url));
// Alles bleibt als gewöhnliche Kommazahl lesbar (-vpf -vtf -vnf), ungenutzte Angaben,
// Namen, Materialien und Zusatzdaten bleiben stehen (-kv -kn -km -ke). Das kostet 9 MB
// gegenüber der kleinsten Fassung, dafür merkt der Spielcode nichts.
export const SCHALTER = ['-cc', '-kn', '-km', '-ke', '-kv', '-vp', '16', '-vt', '16', '-vn', '12', '-vpf', '-vtf', '-vnf'];

export function lies(bytes) {
  const b = Buffer.from(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  if (b.length < 20 || b.readUInt32LE(0) !== 0x46546c67) throw new Error('kein GLB');
  const n = b.readUInt32LE(12);
  return {json: JSON.parse(b.subarray(20, 20 + n).toString('utf8')), rest: b.subarray(20 + n)};
}

export function schreibe(json, rest) {
  let t = Buffer.from(JSON.stringify(json), 'utf8');
  if (t.length % 4) t = Buffer.concat([t, Buffer.alloc(4 - t.length % 4, 0x20)]);
  const kopf = Buffer.alloc(20);
  kopf.writeUInt32LE(0x46546c67, 0);
  kopf.writeUInt32LE(2, 4);
  kopf.writeUInt32LE(20 + t.length + rest.length, 8);
  kopf.writeUInt32LE(t.length, 12);
  kopf.writeUInt32LE(0x4e4f534a, 16);
  return Buffer.concat([kopf, t, rest]);
}

// Was sich selbst bewegt, verformt oder auf fremde Dateien zeigt, bleibt beim Original.
export function ungeeignet(j) {
  if (j.skins?.length || j.animations?.length) return 'bewegt';
  if ((j.meshes || []).some(m => m.weights || m.primitives.some(p => p.targets))) return 'verformt';
  if (j.extensionsRequired?.length) return 'braucht ' + j.extensionsRequired.join(', ');
  if ((j.images || []).some(i => i.bufferView === undefined) || (j.buffers || []).some(b => b.uri)) return 'fremde Dateien';
  if (!(j.meshes || []).length) return 'leer';
  if (j.scenes?.length !== 1) return 'mehrere Szenen';
  return '';
}

const zahl = v => typeof v === 'number';
function gleichWert(a, b, wo) {
  if (zahl(a) && zahl(b)) return Math.abs(a - b) <= 1e-5 * Math.max(1, Math.abs(a)) ? '' : `${wo}: ${a} ≠ ${b}`;
  if (a && b && typeof a === 'object' && typeof b === 'object') {
    const k = [...new Set([...Object.keys(a), ...Object.keys(b)])];
    for (const x of k) {
      const u = gleichWert(a[x], b[x], `${wo}.${x}`);
      if (u) return u;
    }
    return '';
  }
  return a === b ? '' : `${wo}: ${JSON.stringify(a)} ≠ ${JSON.stringify(b)}`;
}

// Vorgabewerte der Norm ergänzen, damit «fehlt» und «steht ausdrücklich da» gleich gelten.
function material(j, i) {
  if (i === undefined) return null;
  const bild = t => {
    if (!t) return undefined;
    const {index, ...r} = t, tx = j.textures[index], b = j.images[tx.source], s = j.samplers?.[tx.sampler] || {};
    return {...r, texCoord: r.texCoord || 0, bytes: j.bufferViews[b.bufferView].byteLength, art: b.mimeType,
      s: s.wrapS ?? 10497, t: s.wrapT ?? 10497, gross: s.magFilter ?? 0, klein: s.minFilter ?? 0};
  };
  const m = j.materials[i], p = m.pbrMetallicRoughness || {}, e = structuredClone(m.extensions || {});
  for (const x of Object.values(e)) for (const k of Object.keys(x)) if (x[k]?.index !== undefined) x[k] = bild(x[k]);
  return {name: m.name || '', farbe: p.baseColorFactor || [1, 1, 1, 1], metall: p.metallicFactor ?? 1, rauh: p.roughnessFactor ?? 1,
    karte: bild(p.baseColorTexture), mr: bild(p.metallicRoughnessTexture), normal: bild(m.normalTexture), ao: bild(m.occlusionTexture),
    glut: bild(m.emissiveTexture), leuchten: m.emissiveFactor || [0, 0, 0], beidseitig: !!m.doubleSided,
    alpha: m.alphaMode || 'OPAQUE', grenze: m.alphaMode === 'MASK' ? m.alphaCutoff ?? .5 : 0, extras: m.extras, mehr: e};
}

const Entpacker = new Function(fs.readFileSync(path.join(HIER, 'meshopt_decoder_reference.js'), 'utf8') + ';return MeshoptDecoder')();
const FELD = {5120: Int8Array, 5121: Uint8Array, 5122: Int16Array, 5123: Uint16Array, 5125: Uint32Array, 5126: Float32Array};

// Ein Wertefeld als Zahlenreihe, auch aus gepackten Dateien.
export function werte({json: j, rest}, i) {
  const a = j.accessors[i], v = j.bufferViews[a.bufferView], e = v.extensions?.EXT_meshopt_compression;
  const F = FELD[a.componentType], n = {SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4}[a.type], eng = n * F.BYTES_PER_ELEMENT;
  const bin = rest.subarray(8);
  let roh, schritt = v.byteStride || eng;
  if (e) {
    v.entpackt ||= (() => {
      const z = new Uint8Array(e.count * e.byteStride);
      Entpacker.decodeGltfBuffer(z, e.count, e.byteStride, new Uint8Array(bin.subarray(e.byteOffset || 0, (e.byteOffset || 0) + e.byteLength)), e.mode, e.filter);
      return z;
    })();
    roh = v.entpackt; schritt = e.byteStride;
  } else roh = bin.subarray(v.byteOffset || 0, (v.byteOffset || 0) + v.byteLength);
  const aus = new F(a.count * n), sicht = new Uint8Array(aus.buffer), ab = a.byteOffset || 0;
  for (let k = 0; k < a.count; k++) sicht.set(roh.subarray(ab + k * schritt, ab + k * schritt + eng), k * eng);
  return aus;
}

// Kennzahlen eines Teils: Fläche, Schwerpunkt, Richtung und Rauminhalt (um den Punkt o),
// dazu alle Einzelflächen. Dreiecke ohne Fläche ändern nichts, ein fehlendes oder
// umgedrehtes schon.
function flaeche(datei, p, o) {
  const P = werte(datei, p.attributes.POSITION), I = p.indices === undefined ? null : werte(datei, p.indices);
  const n = I ? I.length : P.length / 3, m = [0, 0, 0, 0, 0, 0, 0, 0], einzeln = [];
  for (let i = 0; i + 2 < n; i += 3) {
    const [a, b, c] = [0, 1, 2].map(k => 3 * (I ? I[i + k] : i + k));
    const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
    const x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx, f = Math.hypot(x, y, z) / 2;
    m[0] += f; einzeln.push(f);
    for (let k = 0; k < 3; k++) m[1 + k] += f * (P[a + k] + P[b + k] + P[c + k]) / 3;
    m[4] += x / 2; m[5] += y / 2; m[6] += z / 2;
    m[7] += ((P[a] - o[0]) * x + (P[a + 1] - o[1]) * y + (P[a + 2] - o[2]) * z) / 6;
  }
  m.einzeln = einzeln;
  return m;
}

// Fehlen sichtbare Dreiecke (ab einem Zehntausendstel der Fläche)? Wer genau an der Grenze
// liegt, darf durch die Rundung auf die andere Seite fallen.
function fehlend(a, b) {
  const g = a[0] * 1e-4, ab = (l, w) => l.einzeln.filter(f => f >= w).length;
  return Math.max(0, ab(a, g * 1.1) - ab(b, g));
}

const ort = n => n.matrix || {t: n.translation || [0, 0, 0], r: n.rotation || [0, 0, 0, 1], s: n.scale || [1, 1, 1]};

// Vergleicht zwei Knoten samt allem darunter. Gibt die erste Abweichung als Satz zurück.
function knoten(A0, ia, B0, ib, wo, paare) {
  const a = A0.json, b = B0.json, x = a.nodes[ia], y = b.nodes[ib];
  if ((x.name || '') !== (y.name || '')) return `${wo}: Name ${x.name} ≠ ${y.name}`;
  const hier = `${wo}/${x.name || ia}`;
  let u = gleichWert(ort(x), ort(y), hier + ' Lage') || gleichWert(x.extras, y.extras, hier + ' Zusatz') ||
    gleichWert(x.extensions, y.extensions, hier + ' Erweiterung');
  if (u) return u;
  if ((x.mesh === undefined) !== (y.mesh === undefined)) return hier + ': Körper fehlt oder ist neu';
  if (x.mesh !== undefined) {
    const m = a.meshes[x.mesh], n = b.meshes[y.mesh];
    if (m.primitives.length !== n.primitives.length) return `${hier}: ${m.primitives.length} Teile ≠ ${n.primitives.length}`;
    u = gleichWert(m.extras, n.extras, hier + ' Zusatz am Körper');
    if (u) return u;
    for (let i = 0; i < m.primitives.length; i++) {
      const p = m.primitives[i], q = n.primitives[i], teil = `${hier}[${i}]`;
      if ((p.mode ?? 4) !== (q.mode ?? 4)) return teil + ': andere Art';
      const A = Object.keys(p.attributes).sort().join(), B = Object.keys(q.attributes).sort().join();
      if (A !== B) return `${teil}: Angaben ${A} ≠ ${B}`;
      // Das Packwerkzeug erklärt Stoffe für undurchsichtig, wenn ihr Bild keine Löcher hat.
      // Der Lader richtet danach aber auch die Zeichenreihenfolge: Angabe zurückschreiben.
      if (p.material !== undefined && q.material !== undefined) for (const k of ['alphaMode', 'alphaCutoff']) {
        const w = a.materials[p.material][k];
        if (w === undefined) delete b.materials[q.material][k]; else b.materials[q.material][k] = w;
      }
      u = gleichWert(material(a, p.material), material(b, q.material), teil + ' Material');
      if (u) return u;
      const va = a.accessors[p.attributes.POSITION], vb = b.accessors[q.attributes.POSITION];
      const gross = Math.max(...va.max.map((v, k) => v - va.min[k]), 1e-6);
      for (const k of ['min', 'max']) for (let c = 0; c < 3; c++)
        if (Math.abs(va[k][c] - vb[k][c]) > gross * 2e-4) return `${teil}: Mass ${va[k][c]} ≠ ${vb[k][c]}`;
      for (const k of Object.keys(p.attributes)) if (a.accessors[p.attributes[k]].type !== b.accessors[q.attributes[k]].type) return `${teil}: ${k} hat eine andere Form`;
      if ((p.mode ?? 4) === 4) {
        const mitte = va.min.map((v, c) => (v + va.max[c]) / 2), fa = flaeche(A0, p, mitte), fb = flaeche(B0, q, mitte);
        // Der Schwerpunkt darf um ein Tausendstel der Teilgrösse wandern, weit aussen
        // liegende Teile dazu um die Rundung der Kommazahl (0,1 mm auf 1 m Abstand).
        const weit = Math.max(...va.min.map(Math.abs), ...va.max.map(Math.abs));
        if (fehlend(fa, fb)) return `${teil}: ${fehlend(fa, fb)} Dreiecke fehlen`;
        for (let c = 0; c < 8; c++) if (Math.abs(fa[c] - fb[c]) > fa[0] * (c && c < 4 || c === 7 ? gross * 1e-3 + weit * 1e-4 : 1e-3)) return `${teil}: Fläche ${fa[c]} ≠ ${fb[c]}`;
      }
    }
    paare.push([x.mesh, y]);
  }
  const k = x.children || [], l = y.children || [];
  if (k.length !== l.length) return `${hier}: ${k.length} Kinder ≠ ${l.length}`;
  for (let i = 0; i < k.length; i++) {
    u = knoten(A0, k[i], B0, l[i], hier, paare);
    if (u) return u;
  }
  return '';
}

// Prüft die kleine Fassung gegen das Original und schreibt die Namen der Körper zurück.
export function abgleich(A0, B0) {
  const a = A0.json, b = B0.json;
  const k = a.scenes[0].nodes || [], l = b.scenes?.[0]?.nodes || [], paare = [];
  if (k.length !== l.length) return `${k.length} Wurzeln ≠ ${l.length}`;
  // Zweimal: Was der erste Durchgang zurückschreibt, prüft der zweite an allen Teilen.
  for (let i = 0; i < 2 * k.length; i++) {
    const u = knoten(A0, k[i % k.length], B0, l[i % k.length], '', paare);
    if (u) return u;
  }
  const u = gleichWert(a.scenes[0].name || '', b.scenes[0].name || '', 'Szene') ||
    gleichWert(a.scenes[0].extras, b.scenes[0].extras, 'Zusatz der Szene');
  if (u) return u;
  // Gleiche Teile legt das Packwerkzeug zusammen. Der Lader nennt aber namenlose Knoten und die
  // Stücke mehrteiliger Körper nach dem Körper: Dort bekommt jeder Name seinen eigenen Eintrag.
  const eintrag = new Map();
  for (const [x, y] of paare.slice(0, paare.length / 2)) {
    const name = a.meshes[x].name, k = y.mesh + '|' + (name ?? '');
    if (!eintrag.has(y.mesh)) { eintrag.set(y.mesh, k); eintrag.set(k, y.mesh); if (name === undefined) delete b.meshes[y.mesh].name; else b.meshes[y.mesh].name = name; continue; }
    if (eintrag.get(y.mesh) === k || y.name && b.meshes[y.mesh].primitives.length === 1) continue;
    if (!eintrag.has(k)) { const m = {...b.meshes[y.mesh]}; if (name === undefined) delete m.name; else m.name = name; eintrag.set(k, b.meshes.push(m) - 1); }
    y.mesh = eintrag.get(k);
  }
  return '';
}

export async function verkleinere(bytes, pack) {
  const a = lies(bytes), grund = ungeeignet(a.json);
  if (grund) return {grund};
  let aus;
  await pack(['-i', 'ein.glb', '-o', 'aus.glb', ...SCHALTER], {read: () => bytes, write: (n, d) => { aus = Buffer.from(d); }});
  if (!aus) return {grund: 'kein Ergebnis'};
  const b = lies(aus), u = abgleich(a, b);
  if (u) return {grund: 'weicht ab, ' + u};
  for (const v of b.json.bufferViews) delete v.entpackt;
  const neu = schreibe(b.json, b.rest);
  if (neu.length > bytes.length * .8) return {grund: 'lohnt nicht'};
  return {neu};
}

async function arbeiter() {
  const {pack} = await import('./gltfpack/library.js');
  const {von, nach, namen} = workerData, erg = [];
  for (const n of namen) {
    const bytes = fs.readFileSync(path.join(von, n));
    let r;
    try { r = await verkleinere(bytes, pack); } catch (e) { r = {grund: 'Fehler, ' + (e?.message || e)}; }
    if (r.neu) fs.writeFileSync(path.join(nach, n), r.neu);
    erg.push({n, alt: bytes.length, neu: r.neu?.length || 0, grund: r.grund || '',
      v: r.neu ? createHash('sha256').update(r.neu).digest('hex').slice(0, 7) : ''});
  }
  parentPort.postMessage(erg);
}

export function laderText(original, liste) {
  const teil = f => fs.readFileSync(path.join(HIER, f), 'utf8').replace(/^\s*\/\/(?! (This file|Copyright)).*\n/gm, '');
  return original.trimEnd() + '\n\n' + teil('lader.js')
    .replace('/*ENTPACKER*/', () => teil('meshopt_decoder_reference.js'))
    .replace('/*LISTE*/', () => JSON.stringify(liste).slice(1, -1));
}

async function bauen(site) {
  const von = path.join(site, 'models'), nach = path.join(von, 'klein'), lader = path.join(site, 'js/vendor/GLTFLoader.js');
  const original = fs.readFileSync(lader, 'utf8');
  if (original.includes('aban:kleine-modelle')) throw new Error('Der Lader trägt die kleinen Modelle schon.');
  fs.rmSync(nach, {recursive: true, force: true});
  fs.mkdirSync(nach, {recursive: true});
  const namen = fs.readdirSync(von).filter(n => /^[\w-]+\.glb$/.test(n))
    .map(n => [fs.statSync(path.join(von, n)).size, n]).sort((a, b) => b[0] - a[0]).map(x => x[1]);
  const zahlArbeiter = Math.max(1, Math.min(4, os.availableParallelism?.() || os.cpus().length, namen.length));
  const erg = (await Promise.all(Array.from({length: zahlArbeiter}, (_, i) => new Promise((ok, no) => {
    const w = new Worker(fileURLToPath(import.meta.url), {workerData: {von, nach, namen: namen.filter((n, k) => k % zahlArbeiter === i)}});
    w.once('message', ok); w.once('error', no); w.once('exit', c => c && no(new Error('Arbeiter endete mit ' + c)));
  })))).flat().sort((a, b) => a.n < b.n ? -1 : 1);
  const klein = erg.filter(e => e.neu), liste = Object.fromEntries(klein.map(e => [e.n.slice(0, -4), e.v]));
  // Zuletzt der Lader: Bricht vorher etwas ab, bleibt die Seite beim Original.
  fs.writeFileSync(lader, laderText(original, liste));
  const mb = l => (l / 1e6).toFixed(1) + ' MB', su = (l, k) => l.reduce((s, e) => s + e[k], 0), rest = {};
  for (const e of erg) if (!e.neu) { const g = e.grund.split(',')[0]; (rest[g] ||= []).push(e); }
  console.log(`Kleine Modelle: ${klein.length} von ${erg.length}, ${mb(su(klein, 'alt'))} -> ${mb(su(klein, 'neu'))}`);
  for (const [g, l] of Object.entries(rest)) console.log(`  Original bleibt (${g}): ${l.length}, ${mb(su(l, 'alt'))}`);
  if (process.env.GENAU) for (const e of erg) if (!e.neu) console.log('   ', e.n, e.grund);
}

if (!isMainThread && workerData?.namen) await arbeiter();
else if (isMainThread && process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const site = process.argv[2];
  if (!site || !fs.existsSync(path.join(site, 'models'))) { console.error('Aufruf: node tools/modelle_klein/packen.mjs <Ordner der fertigen Seite>'); process.exit(2); }
  try { await bauen(site); } catch (e) {
    fs.rmSync(path.join(site, 'models/klein'), {recursive: true, force: true});
    console.error('Kleine Modelle nicht gebaut, die Originale bleiben: ' + (e?.stack || e));
    process.exit(1);
  }
}
