// Aufruf: node --test tools/modelle_klein/test.mjs (ohne Browser, wenige Sekunden)
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import {fileURLToPath} from 'node:url';
import {pack} from './gltfpack/library.js';
import {SCHALTER, abgleich, laderText, lies, schreibe, ungeeignet, verkleinere, werte} from './packen.mjs';

const MODELLE = fileURLToPath(new URL('../../models/', import.meta.url));
const roh = n => fs.readFileSync(MODELLE + n + '.glb');
async function gepackt(n) {
  let aus;
  await pack(['-i', 'a.glb', '-o', 'b.glb', ...SCHALTER], {read: () => roh(n), write: (f, d) => { aus = Buffer.from(d); }});
  return lies(aus);
}

test('Häuser, Möbel und Pflanzen werden deutlich kleiner und behalten die Namen ihrer Körper', async () => {
  for (const [n, hoechstens] of [['th3_kiosk', .5], ['th10_bibliothek', .3], ['bd_house_b', .8], ['lp_tree', .8], ['th_ficus', .8]]) {
    const alt = roh(n), {neu, grund} = await verkleinere(alt, pack);
    assert.equal(grund, undefined, n + ': ' + grund);
    assert.ok(neu.length < alt.length * hoechstens, `${n}: ${alt.length} -> ${neu.length}`);
    assert.equal(neu.readUInt32LE(8), neu.length, 'Länge im Kopf');
    // So benennt der Lader: nach dem Knoten, sonst nach dem Körper; Stücke immer nach dem Körper.
    const namen = ({json: j}) => j.nodes.filter(k => k.mesh !== undefined).map(k => [k.name || j.meshes[k.mesh].name, j.meshes[k.mesh].primitives.length > 1 ? j.meshes[k.mesh].name : ''].join('|')).sort();
    assert.deepEqual(namen(lies(neu)), namen(lies(alt)), n);
    assert.deepEqual(lies(neu).json.extensionsRequired.sort(), ['EXT_meshopt_compression', 'KHR_mesh_quantization'], 'nur was unser Lader kennt');
    for (const m of lies(neu).json.meshes) for (const p of m.primitives)
      for (const k of ['POSITION', 'NORMAL', 'TEXCOORD_0']) if (p.attributes[k] !== undefined)
        assert.equal(lies(neu).json.accessors[p.attributes[k]].componentType, 5126, `${n} ${k} bleibt eine Kommazahl`);
  }
});

test('Was sich bewegt oder nach dem Packen abweicht, bleibt beim Original', async () => {
  assert.equal((await verkleinere(roh('th_mann'), pack)).grund, 'bewegt');
  assert.match((await verkleinere(roh('nf_turret_single'), pack)).grund, /^weicht ab, .*Mass/);
  const j = lies(roh('th3_kiosk')).json;
  assert.equal(ungeeignet(j), '');
  assert.equal(ungeeignet({...j, skins: [{}]}), 'bewegt');
  assert.equal(ungeeignet({...j, extensionsRequired: ['KHR_draco_mesh_compression']}), 'braucht KHR_draco_mesh_compression');
  assert.equal(ungeeignet({...j, images: [{uri: 'bild.png'}]}), 'fremde Dateien');
  assert.equal(ungeeignet({...j, meshes: [{primitives: [{attributes: {}, targets: [{}]}]}]}), 'verformt');
});

test('Der Abgleich bemerkt jede Art von Schaden', async () => {
  const a = lies(roh('th10_bibliothek'));
  const schaden = {
    'ohne Schaden': [() => {}, ''],
    'Name': [b => { b.json.nodes[b.json.scenes[0].nodes[2]].name = 'anders'; }, /Name/],
    'Teil fehlt': [b => { b.json.scenes[0].nodes.pop(); }, /Wurzeln/],
    'verschoben': [b => { const n = b.json.nodes[b.json.scenes[0].nodes[1]]; delete n.matrix; n.translation = [9, 9, 9]; }, /Lage/],
    'Farbe': [b => { b.json.materials[0].pbrMetallicRoughness = {baseColorFactor: [1, 0, 1, 1]}; }, /Material/],
    'einseitig': [b => { for (const m of b.json.materials) m.doubleSided = !m.doubleSided; }, /beidseitig/],
    'Angabe fehlt': [b => { for (const m of b.json.meshes) for (const p of m.primitives) delete p.attributes.NORMAL; }, /Angaben/],
    'Dreiecke umgedreht': [b => dreiecke(b, (I) => { for (let i = 0; i < I.length; i += 3) [I[i], I[i + 1]] = [I[i + 1], I[i]]; }), /Fläche/],
    'kleines Dreieck fehlt': [b => dreiecke(b, (I, f) => { const k = 3 * f.indexOf(Math.min(...f.filter(x => x > 1.3e-4))); I[k + 1] = I[k + 2] = I[k]; }), /1 Dreiecke fehlen/],
    'grosses Dreieck fehlt': [b => dreiecke(b, (I, f) => { const k = 3 * f.indexOf(Math.max(...f)); I[k + 1] = I[k + 2] = I[k]; }), /Dreiecke fehlen/],
  };
  for (const [n, [tu, soll]] of Object.entries(schaden)) {
    const b = await gepackt('th10_bibliothek');
    tu(b);
    const u = abgleich(a, b);
    if (soll === '') assert.equal(u, '', n); else assert.match(u, soll, n);
  }
  // Ersetzt die Reihenfolge der Ecken des ersten Teils durch ungepackte, veränderte Werte.
  function dreiecke(b, tu) {
    const p = b.json.meshes[b.json.nodes[b.json.scenes[0].nodes[0]].mesh].primitives[0];
    const I = Uint32Array.from(werte(b, p.indices)), P = werte(b, p.attributes.POSITION), f = [];
    for (let i = 0; i < I.length; i += 3) {
      const [o, u, v] = [0, 1, 2].map(k => P.subarray(3 * I[i + k], 3 * I[i + k] + 3)), d = (a, k) => a[k] - o[k];
      f.push(Math.hypot(d(u, 1) * d(v, 2) - d(u, 2) * d(v, 1), d(u, 2) * d(v, 0) - d(u, 0) * d(v, 2), d(u, 0) * d(v, 1) - d(u, 1) * d(v, 0)));
    }
    const ganz = f.reduce((a, x) => a + x, 0);
    tu(I, f.map(x => x / ganz)); // Anteile an der Fläche des Teils
    const c = b.json.accessors[p.indices], neu = {...c, componentType: 5125, byteOffset: 0, bufferView: b.json.bufferViews.length};
    const ab = b.rest.length - 8; b.rest = Buffer.concat([b.rest, Buffer.from(I.buffer)]);
    b.json.bufferViews.push({buffer: 0, byteOffset: ab, byteLength: I.byteLength});
    p.indices = b.json.accessors.push(neu) - 1;
  }
});

test('Durchsichtigkeit steht nach dem Packen wieder wie im Original', async () => {
  const b = lies((await verkleinere(roh('th_ficus'), pack)).neu).json, a = lies(roh('th_ficus')).json;
  const alpha = j => j.materials.map(m => m.name + ':' + (m.alphaMode || 'OPAQUE')).sort();
  assert.deepEqual(alpha(b), alpha(a));
  assert.ok(alpha(a).some(x => x.endsWith(':MASK')), 'Das Prüfmodell hat ein Blatt mit Löchern');
});

// Ein Lader zum Nachstellen: merkt sich die Adressen und antwortet nach Plan.
const fund = wert => wert && wert.parser ? wert : {wert, scenes: [], parser: {json: {}, associations: new Map()}};
function seite(plan, suche = '') {
  const rufe = [];
  class GLTFLoader { constructor() { this.path = ''; this.meshoptDecoder = null; } setMeshoptDecoder(d) { this.meshoptDecoder = d; return this; }
    load(url, ok, fort, fehl) { rufe.push(url); const a = plan(url, this); if (a instanceof Error) { if (fehl) fehl(a); } else this.parse(a, '', ok, fehl); }
    parse(a, pfad, ok, fehl) { try { if (ok) ok(fund(a)); } catch (e) { if (fehl) fehl(e); } } }
  const w = {THREE: {GLTFLoader}, location: {search: suche}}; w.window = w;
  vm.runInNewContext(laderText('/* Lader */', {kiosk: 'abc1234', 'th-baum_2': 'fff0000'}), w);
  return {w, rufe, lade: (u, vor) => { const l = new w.THREE.GLTFLoader(); if (vor) vor(l); const r = {ok: 0, fehl: 0, l}; l.load(u, g => { r.ok++; r.g = g; }, null, () => r.fehl++); return r; }};
}

test('Der Umweg holt die kleine Fassung und fällt genau einmal auf das Original zurück', () => {
  let s = seite(u => u);
  let r = s.lade('/models/kiosk.glb');
  assert.deepEqual(s.rufe, ['/models/klein/kiosk.glb?v=abc1234']);
  assert.ok(r.ok === 1 && r.fehl === 0 && typeof r.l.meshoptDecoder.decodeGltfBuffer === 'function');
  for (const u of ['models/kiosk.glb', 'https://abannews.com/models/th-baum_2.glb']) s.lade(u);
  assert.deepEqual(s.rufe.slice(1), ['/models/klein/kiosk.glb?v=abc1234', '/models/klein/th-baum_2.glb?v=fff0000']);
  s = seite(u => /klein/.test(u) ? new Error('404') : 'original');
  r = s.lade('/models/kiosk.glb');
  assert.deepEqual(s.rufe, ['/models/klein/kiosk.glb?v=abc1234', '/models/kiosk.glb']);
  assert.ok(r.ok === 1 && r.g.wert === 'original' && r.fehl === 0);
  s = seite(() => new Error('Netz weg'));
  r = s.lade('/models/kiosk.glb');
  assert.ok(s.rufe.length === 2 && r.ok === 0 && r.fehl === 1);
});

test('Alles andere bleibt unberührt', () => {
  const s = seite(u => u);
  for (const u of ['/models/unbekannt.glb', '/models/constructor.glb', '/models/__proto__.glb', '/models/stl/kiosk.glb', '/models/kiosk.glb?v=2', './models/kiosk.glb', '/audio/kiosk.glb', 'blob:https://abannews.com/1']) {
    s.lade(u); assert.equal(s.rufe.at(-1), u); assert.equal(s.w.THREE.GLTFLoader.klein(u), u);
  }
  s.lade('kiosk.glb', l => { l.path = '/models/'; }); assert.equal(s.rufe.at(-1), 'kiosk.glb');
  const aus = seite(u => u, '?fps&grosseModelle'); aus.lade('/models/kiosk.glb'); assert.deepEqual(aus.rufe, ['/models/kiosk.glb']);
});

test('Seiten mit eigenem Ladeweg bekommen die kleine Adresse und den Entpacker', () => {
  const {w} = seite(u => u), l = new w.THREE.GLTFLoader(); let g;
  assert.equal(w.THREE.GLTFLoader.klein('/models/kiosk.glb'), '/models/klein/kiosk.glb?v=abc1234');
  l.parse('Daten', '/models/klein/', x => { g = x; });
  assert.ok(g.wert === 'Daten' && typeof l.meshoptDecoder.decodeGltfBuffer === 'function');
  const eigener = {}; l.meshoptDecoder = eigener; l.parse('x', ''); assert.equal(l.meshoptDecoder, eigener, 'ein gesetzter Entpacker bleibt');
  for (const s of ['lebenspfad', 'neon-racer', 'neon-survivor']) {
    const t = fs.readFileSync(new URL(`../../${s}.html`, import.meta.url), 'utf8');
    assert.match(t, /fetch\(THREE\.GLTFLoader\.klein\?THREE\.GLTFLoader\.klein\(url\):url,/, s);
  }
});

test('Geschwister stehen wie in der Datei, egal welches Teil zuerst fertig war', () => {
  const ding = (name, ...children) => ({name, children, traverse(f) { f(this); this.children.forEach(c => c.traverse(f)); }});
  const welt = gepackt => {
    // Knoten 1 (Haus) hat zwei Körper ohne Nummer und danach die Knoten 4, 0, 3. Auf oberster Ebene steht 2 vor 1.
    const json = {scenes: [{nodes: [2, 1]}], nodes: [{}, {children: [4, 0, 3]}, {}, {}, {}], ...(gepackt ? {extensionsUsed: ['EXT_meshopt_compression']} : {})};
    const k = [0, 1, 2, 3, 4].map(i => ding('k' + i)); k[1].children = [ding('a'), ding('b'), k[3], k[4], k[0]];
    return {scenes: [ding('szene', k[1], k[2])], parser: {json, associations: new Map(k.map((o, index) => [o, {type: 'nodes', index}]))}};
  };
  const folge = gepackt => { const r = seite(() => welt(gepackt)).lade('/models/kiosk.glb'), n = []; assert.equal(r.ok, 1); r.g.scenes[0].traverse(o => n.push(o.name)); return n.join(' '); };
  assert.equal(folge(true), 'szene k2 k1 a b k4 k0 k3');
  assert.equal(folge(false), 'szene k1 a b k3 k4 k0 k2', 'Originale bleiben, wie sie sind');
});

test('Ein Fehler im Spielcode löst kein zweites Laden aus', () => {
  const s = seite(u => u), l = new s.w.THREE.GLTFLoader(); let n = 0, f = 0;
  l.load('/models/kiosk.glb', () => { n++; throw new Error('Fehler im Spiel'); }, null, () => f++);
  assert.ok(n === 1 && f === 1 && s.rufe.length === 1);
});

test('Kopf und Inhalt einer Datei überstehen Schreiben und Lesen', () => {
  const a = lies(roh('th3_kiosk')), b = schreibe({...a.json, asset: {version: '2.0', generator: 'ä'}}, a.rest), c = lies(b);
  assert.equal(b.length % 4, 0); assert.equal(c.json.asset.generator, 'ä'); assert.deepEqual(c.rest, a.rest);
  assert.throws(() => lies(Buffer.from('kein Modell, nur Text, aber lang genug')), /kein GLB/);
});
