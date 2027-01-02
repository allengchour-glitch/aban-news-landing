// Lädt Karten, Bilder und Modelle und meldet den Fortschritt.
import * as T from './drei.js';
import {stand} from './stand.js';
const ARTEN = {u1: Uint8Array, i1: Int8Array, u2: Uint16Array, i2: Int16Array, u4: Uint32Array, f4: Float32Array};

// Eine Packung: gzip( Länge des Kopfs, Kopf als JSON, Zahlenfelder )
export async function packung(url, fort) {
  const a = await fetch(stand(url)); if (!a.ok) throw new Error(`${url}: ${a.status}`); let strom = a.body;
  if (fort) { const ganz = +a.headers.get('content-length') || 0; let da = 0; strom = strom.pipeThrough(new TransformStream({transform(t, c) { da += t.length; fort(da, ganz); c.enqueue(t); }})); }
  const b = await new Response(strom.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); return oeffnen(b);
}
export function oeffnen(b) { const n = new DataView(b).getUint32(0, true), k = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 4, n))), o = 4 + n; k.feld = f => f.e ? entpackt(b, o, f) : new ARTEN[f.t](b, o + f.o, f.n); return k; }
// Gegenstück zu bau/dicht.py. e = 1: Unterschied zum vorigen, Bytes nach Ebenen; 2: nur nach Ebenen; 3: Eckennummern gegen die höchste bisher gesehene
function entpackt(b, o, f) {
  const a = new ARTEN[f.t](f.n), B = a.BYTES_PER_ELEMENT, c = f.c || 1, z = f.n / c, q = new Uint8Array(b, o + f.o, f.n * (f.e === 3 ? 2 : B));
  if (f.e === 3) { let hoch = 0; for (let i = 0; i < z; i++) { const h = q[i] | q[z + i] << 8; a[i] = hoch - h; if (!h) hoch++; } return a; }
  for (let k = 0; k < c; k++) { const p = k * B * z; let v = 0; if (f.e === 2) { for (let i = 0, j = k; i < z; i++, j += c) a[j] = B === 1 ? q[p + i] : q[p + i] | q[p + z + i] << 8; continue; } if (B === 1) for (let i = 0, j = k; i < z; i++, j += c) { const d = q[p + i]; a[j] = v += d >> 1 ^ -(d & 1); } else for (let i = 0, j = k; i < z; i++, j += c) { const d = q[p + i] | q[p + z + i] << 8; a[j] = v += d >> 1 ^ -(d & 1); } }
  return a;
}

// Formate der Grafikkarte: [Nummer für den Packer, three-Format, Byte je 4x4-Block]
function formate(r) {
  const gl = r.getContext(), x = n => !!gl.getExtension(n);
  if (x('WEBGL_compressed_texture_s3tc') && x('WEBGL_compressed_texture_s3tc_srgb')) return {ohne: [2, T.RGB_S3TC_DXT1_Format], mit: [3, T.RGBA_S3TC_DXT5_Format]};
  if (x('WEBGL_compressed_texture_etc')) return {ohne: [0, T.RGB_ETC2_Format], mit: [1, T.RGBA_ETC2_EAC_Format]};
  if (x('WEBGL_compressed_texture_astc')) return {ohne: [10, T.RGBA_ASTC_4x4_Format], mit: [10, T.RGBA_ASTC_4x4_Format]};
  return {ohne: [13, null], mit: [13, null]};
}

export class Bilder {
  constructor(r, ordner, {stufe = 0, aniso = 4} = {}) { this.ordner = ordner; this.f = formate(r); this.stufe = stufe; this.aniso = aniso; this.nr = 0; this.warte = new Map; this.bytes = 0; this.arbeiter = Array.from({length: Math.min(4, Math.max(1, (navigator.hardwareConcurrency || 2) - 1))}, () => { const w = new Worker(new URL('packer-arbeiter.js', import.meta.url)); w.onmessage = ({data}) => { const [ja, nein] = this.warte.get(data.nr); this.warte.delete(data.nr); if (data.fehler) return nein(new Error(data.fehler)); this.bytes += data.bytes; ja(data.stufen); }; w.onerror = e => { for (const [, nein] of this.warte.values()) nein(new Error('Bildarbeiter: ' + (e.message || 'nicht gestartet'))); this.warte.clear(); }; return w; }); }
  // stufe: so viele grosse Stufen weglassen; die erste spart auch das Herunterladen (Ordner klein/)
  holen(name, mit, stufe) { const nr = this.nr++, w = this.arbeiter[nr % this.arbeiter.length], s = stufe ?? this.stufe; return new Promise((ja, nein) => { this.warte.set(nr, [ja, nein]); w.postMessage({nr, url: new URL(stand(`${this.ordner}${s > 0 ? 'klein/' : ''}${name}.ktx2`), location.href).href, format: this.f[mit ? 'mit' : 'ohne'][0], stufe: Math.max(0, s - 1)}); }); }
  fertig(t, farbe) { t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = farbe ? T.SRGBColorSpace : T.NoColorSpace; t.anisotropy = this.aniso; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; }
  // Viele gleich grosse Bilder als Stapel (Textur mit Ebenen)
  async stapel(namen, mit, farbe, stufe, fort) {
    const B = await Promise.all(namen.map(n => this.holen(n, mit, stufe).then(x => (fort && fort(), x)))), f = this.f[mit ? 'mit' : 'ohne'][1], L = Math.min(...B.map(b => b.length)), M = [];
    for (let l = 0; l < L; l++) { const g = B[0][l].d.length, d = new Uint8Array(g * B.length); B.forEach((b, i) => { if (b[l].d.length !== g) throw new Error('Bildgrösse passt nicht: ' + namen[i]); d.set(b[l].d, i * g); b[l].d = null; }); M.push({data: d, width: B[0][l].w, height: B[0][l].h}); }
    if (!f) { const t = new T.DataArrayTexture(M[0].data, M[0].width, M[0].height, B.length); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; this.fertig(t, farbe); t.generateMipmaps = true; return t; }
    return this.fertig(new T.CompressedArrayTexture(M, M[0].width, M[0].height, B.length, f, T.UnsignedByteType), farbe);
  }
  // Ein einzelnes Bild
  async eins(name, mit, farbe, stufe) { const B = await this.holen(name, mit, stufe), f = this.f[mit ? 'mit' : 'ohne'][1]; if (!f) { const t = new T.DataTexture(B[0].d, B[0].w, B[0].h); t.format = T.RGBAFormat; this.fertig(t, farbe); t.generateMipmaps = true; return t; } return this.fertig(new T.CompressedTexture(B.map(b => ({data: b.d, width: b.w, height: b.h})), B[0].w, B[0].h, f, T.UnsignedByteType), farbe); }
  ende() { this.arbeiter.forEach(w => w.terminate()); this.arbeiter = []; }
}

// kopf: Bild steht im Speicher auf dem Kopf (Lichtkarten kommen schon so aus Blender)
export async function webp(url, farbe, kopf = true) { const a = await fetch(stand(url)); if (!a.ok) throw new Error(`${url}: ${a.status}`); const b = await createImageBitmap(await a.blob(), {colorSpaceConversion: 'none', premultiplyAlpha: 'none', imageOrientation: kopf ? 'flipY' : 'from-image'}), t = new T.Texture(b); t.flipY = false; t.wrapS = t.wrapT = T.ClampToEdgeWrapping; t.colorSpace = farbe ? T.SRGBColorSpace : T.NoColorSpace; t.minFilter = t.magFilter = T.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; }

/** Ein Bild als Zahlen im Speicher (RGBA, oben links zuerst). */
export async function punkte(url) { const a = await fetch(stand(url)); if (!a.ok) throw new Error(`${url}: ${a.status}`); const b = await createImageBitmap(await a.blob(), {colorSpaceConversion: 'none', premultiplyAlpha: 'none'}), c = document.createElement('canvas'); c.width = b.width; c.height = b.height; const x = c.getContext('2d', {willReadFrequently: true}); x.drawImage(b, 0, 0); const d = x.getImageData(0, 0, b.width, b.height); b.close(); c.width = 1; return {b: d.width, h: d.height, d: new Uint8Array(d.data.buffer)}; }
