// Ein Arbeiter des Bilderpackers: liest Aufträge (roh RGBA) und schreibt KTX2, dazu unter klein/ dasselbe Bild in halber Grösse für Handys.
// Der Packer (Basis Universal, Apache 2.0) kommt aus dem npm-Paket ktx2-encoder (MIT); Ort über KF_PACKER.
import fs from 'fs'; import path from 'path'; import {pathToFileURL} from 'url';
const ort = process.env.KF_PACKER || (process.env.KF_QUELLEN || new URL('../quellen', import.meta.url).pathname) + '/packer/package/dist/basis/basis_encoder.js', BASIS = (await import(pathToFileURL(ort).href)).default, M = await BASIS(); M.initializeBasis();
function packen(d, w, h, a, aus) {
  const e = new M.BasisEncoder(), farbe = a.art === 'd'; e.setCreateKTX2File(true); e.setTexType(0); e.setMipGen(true); e.setMipSmallestDimension(1); e.setYFlip(true); e.setUASTC(false); e.setQualityLevel(a.q); e.setETC1SCompressionLevel(2); e.setPerceptual(farbe); e.setMipSRGB(farbe); e.setKTX2AndBasisSRGBTransferFunc(farbe); e.setMipWrapping(true);
  if (a.art === 'n') e.setForceAlpha(true);
  if (!e.setSliceSourceImage(0, d, w, h, 0)) throw new Error('Bild ' + aus); const o = new Uint8Array(w * h * 6 + 65536), n = e.encode(o); e.delete(); if (!n) throw new Error('packen ' + aus); fs.mkdirSync(path.dirname(aus), {recursive: true}); fs.writeFileSync(aus, o.subarray(0, n));
}
// je vier Punkte werden einer; Farbe im Licht gemittelt (Quadrat), alles andere gerade
function halb(d, w, h, farbe) { const W = w >> 1, H = h >> 1, o = new Uint8Array(W * H * 4); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) { const a = (y * 2 * w + x * 2) * 4, b = a + w * 4, z = (y * W + x) * 4; for (let k = 0; k < 4; k++) { const p = d[a + k], q = d[a + 4 + k], r = d[b + k], s = d[b + 4 + k]; o[z + k] = farbe && k < 3 ? Math.round(Math.sqrt((p * p + q * q + r * r + s * s) / 4)) : p + q + r + s + 2 >> 2; } } return o; }
for (const a of JSON.parse(fs.readFileSync(process.argv[2]))) { const d = new Uint8Array(fs.readFileSync(a.roh)); packen(d, a.w, a.h, a, a.aus); packen(halb(d, a.w, a.h, a.art === 'd'), a.w >> 1, a.h >> 1, a, path.join(path.dirname(a.aus), 'klein', path.basename(a.aus))); }
