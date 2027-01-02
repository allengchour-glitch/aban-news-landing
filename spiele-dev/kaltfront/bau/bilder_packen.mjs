// Ein Arbeiter des Bilderpackers: liest Aufträge (roh RGBA) und schreibt KTX2. Der Packer (Basis Universal, Apache 2.0) kommt aus dem npm-Paket ktx2-encoder (MIT); Ort über KF_PACKER.
import fs from 'fs'; import {pathToFileURL} from 'url';
const ort = process.env.KF_PACKER || (process.env.KF_QUELLEN || new URL('../quellen', import.meta.url).pathname) + '/packer/package/dist/basis/basis_encoder.js', BASIS = (await import(pathToFileURL(ort).href)).default, M = await BASIS(); M.initializeBasis();
for (const a of JSON.parse(fs.readFileSync(process.argv[2]))) {
  const e = new M.BasisEncoder(), farbe = a.art === 'd'; e.setCreateKTX2File(true); e.setTexType(0); e.setMipGen(true); e.setMipSmallestDimension(1); e.setYFlip(true); e.setUASTC(false); e.setQualityLevel(a.q); e.setETC1SCompressionLevel(2); e.setPerceptual(farbe); e.setMipSRGB(farbe); e.setKTX2AndBasisSRGBTransferFunc(farbe); e.setMipWrapping(true);
  if (a.art === 'n') e.setForceAlpha(true);
  const d = new Uint8Array(fs.readFileSync(a.roh)); if (!e.setSliceSourceImage(0, d, a.w, a.h, 0)) throw new Error('Bild ' + a.aus); const o = new Uint8Array(a.w * a.h * 6 + 65536), n = e.encode(o); e.delete(); if (!n) throw new Error('packen ' + a.aus); fs.writeFileSync(a.aus, o.subarray(0, n));
}
