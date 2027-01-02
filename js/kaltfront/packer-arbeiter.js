// Arbeiter: packt KTX2-Bilder (Basis Universal, Apache 2.0) in das Format um, das die Grafikkarte kennt.
let M;
const bereit = (async () => { importScripts('basis/basis_transcoder.js'); M = await BASIS({locateFile: f => 'basis/' + f}); M.initializeBasis(); })();
onmessage = async ({data: {nr, url, format, stufe}}) => {
  try {
    await bereit; const a = await fetch(url); if (!a.ok) throw new Error(url + ' ' + a.status); const roh = new Uint8Array(await a.arrayBuffer()), k = new M.KTX2File(roh);
    if (!k.isValid()) throw new Error('kein Bild: ' + url); const L = k.getLevels(), w = k.getWidth(), h = k.getHeight(), ab = Math.min(stufe || 0, L - 1); if (!k.startTranscoding()) throw new Error('Auspacken: ' + url);
    const S = []; for (let m = ab; m < L; m++) { const d = new Uint8Array(k.getImageTranscodedSizeInBytes(m, 0, 0, format)); if (!k.transcodeImage(d, m, 0, 0, format, 0, -1, -1)) throw new Error('Stufe ' + m + ': ' + url); S.push({w: Math.max(1, w >> m), h: Math.max(1, h >> m), d}); }
    k.close(); k.delete(); postMessage({nr, stufen: S, bytes: roh.length}, S.map(s => s.d.buffer));
  } catch (e) { postMessage({nr, fehler: String(e && e.message || e)}); }
};
