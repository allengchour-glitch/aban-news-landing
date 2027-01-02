// Lädt eine Karte ohne Grafik (für Tests in Node).
import fs from 'fs'; import zlib from 'zlib'; import {fileURLToPath} from 'url'; import path from 'path';
import {Fest} from '../../js/kaltfront/koerper.js'; import {Wege} from '../../js/kaltfront/wege.js';
const A = {u1: Uint8Array, i1: Int8Array, u2: Uint16Array, u4: Uint32Array, f4: Float32Array}, hier = path.dirname(fileURLToPath(import.meta.url));
export function packung(p) { const r = zlib.gunzipSync(fs.readFileSync(p)), n = r.readUInt32LE(0), k = JSON.parse(r.subarray(4, 4 + n)); k.feld = f => { const T = A[f.t], o = r.byteOffset + 4 + n + f.o; return new T(r.buffer.slice(o, o + f.n * T.BYTES_PER_ELEMENT)); }; return k; }
export function wege(k) { const f = k.felder; return new Wege({z: k.z, lo: k.lo, nx: k.nx, nz: k.nz, n: k.n, ort: k.feld(f.ort), nb: k.feld(f.nb), art: k.feld(f.art), duck: k.feld(f.duck), sicht: k.feld(f.deck)}); }
export function welt(name = 'kaverne') { const o = path.join(hier, '../../assets/kaltfront', name), k = packung(path.join(o, name + '.bin')); return {fest: new Fest(k.feld(k.fest.ort), k.feld(k.fest.i), k.feld(k.fest.sorte), k.fest.sorten), wege: wege(packung(path.join(o, 'wege.bin'))), spiel: k.spiel, zonen: k.zonen}; }
