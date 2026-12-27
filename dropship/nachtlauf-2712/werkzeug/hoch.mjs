// hoch.mjs: Bilddateien zu Shopify hochladen (Zwischenablage), liefert Dateiname -> Adresse fuer productUpdate(media)
import { g } from './g.mjs';
import { readFileSync, statSync } from 'fs';
import { basename } from 'path';
export async function hochladen(dateien) {
  const aus = {};
  for (let i = 0; i < dateien.length; i += 20) {
    const teil = dateien.slice(i, i + 20);
    const r = (await g('mutation($i:[StagedUploadInput!]!){stagedUploadsCreate(input:$i){stagedTargets{url resourceUrl parameters{name value}} userErrors{message}}}', { i: teil.map(f => ({ filename: basename(f), mimeType: 'image/jpeg', resource: 'IMAGE', httpMethod: 'POST', fileSize: String(statSync(f).size) })) })).stagedUploadsCreate;
    if (r.userErrors.length) throw new Error(JSON.stringify(r.userErrors));
    await Promise.all(teil.map(async (f, j) => {
      const t = r.stagedTargets[j], fd = new FormData();
      for (const p of t.parameters) fd.append(p.name, p.value);
      fd.append('file', new Blob([readFileSync(f)], { type: 'image/jpeg' }), basename(f));
      const a = await fetch(t.url, { method: 'POST', body: fd });
      if (!a.ok) throw new Error(f + ' ' + a.status + ' ' + (await a.text()).slice(0, 200));
      aus[basename(f)] = t.resourceUrl;
    }));
  }
  return aus;
}
