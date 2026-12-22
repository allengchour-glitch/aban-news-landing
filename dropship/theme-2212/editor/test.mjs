// test.mjs: Gestalter auf der echten Seite, 390 px. node test.mjs <alt|neu|live> <voll|kurz> <handle[?variant=id]> ...
// live = nach dem Einspielen, ohne Eingriff in die Antwort. neu = Skript-Tag wie im neuen Theme-Kopf wird in die HTML-Antwort eingesetzt; nichts wird im Shop geschrieben. Uploads zu Cloudinary werden abgefangen
// (keine Testdateien im Speicher) und die abgefangene Datei ist die Druckdatei. Der Warenkorb der Test-Sitzung wird am Ende geleert, nichts wird bestellt.
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { starte } from '../../../tools/browser.mjs';
const H = path.dirname(fileURLToPath(import.meta.url)), REPO = path.resolve(H, '../../..');
const MOTIV = REPO + '/dropship/chatgpt-seiten-2212/selbst-gestalten/motiv.jpg', BILDER = process.env.BILDER || '/tmp';
const [modus, umfang, ...ziele] = process.argv.slice(2); let schlecht = 0;
const b = await starte();
for (const ziel of ziele) {
  const kurz = ziel.slice(0, 7) + (ziel.includes('?') ? '-v' : ''); const erg = {};
  const L = (n, w) => { erg[n] = w; console.log(`[${modus} ${kurz}] ${n}: ${typeof w === 'object' ? JSON.stringify(w) : w}`); };
  const P = (n, ok, w = '') => { if (!ok) schlecht++; console.log(`[${modus} ${kurz}] ${ok ? 'OK  ' : 'FEHL'} ${n} ${w}`); };
  const c = await b.newContext({ viewport: { width: 390, height: 844 }, locale: 'de-CH', isMobile: true, hasTouch: true });
  const hoch = [];
  await c.exposeBinding('__lxHoch', (_s, b64) => { hoch.push(Buffer.from(b64, 'base64')); return 'https://res.cloudinary.com/dwyi6kkrl/image/upload/lxtest/' + (hoch.length - 1) + '.png'; });
  await c.addInitScript(() => { const f0 = window.fetch; window.fetch = async function (u, o) {
    if (String(u && u.url || u).includes('api.cloudinary.com')) { const d = o.body.get('file'), a = new Uint8Array(await d.arrayBuffer()); let s = ''; for (let i = 0; i < a.length; i += 32768) s += String.fromCharCode.apply(null, a.subarray(i, i + 32768));
      return new Response(JSON.stringify({ secure_url: await window.__lxHoch(btoa(s)) }), { status: 200, headers: { 'Content-Type': 'application/json' } }); }
    return f0.apply(this, arguments); }; });
  await c.route('https://res.cloudinary.com/dwyi6kkrl/image/upload/**', r => { const m = /lxtest\/(\d+)/.exec(r.request().url()); return m ? r.fulfill({ body: hoch[+m[1]], contentType: 'image/png', headers: { 'access-control-allow-origin': '*' } }) : r.continue(); });
  await c.route('**/__lx/*.js', r => r.fulfill({ path: H + '/neu/' + r.request().url().split('/').pop(), contentType: 'application/javascript' }));
  if (modus === 'neu') await c.route(u => /^\/(fr\/|it\/)?products\//.test(u.pathname), async r => {
    if (r.request().resourceType() !== 'document') return r.continue();
    const a = await r.fetch(); let t = await a.text(); const d = /\/lspod-designer-v6-6\.4\.0-tasse1-/.test(t) ? 'lspod-designer-v6-6.4.0-tasse1-lx1.js' : 'lspod-designer-v6-6.4.0-lx1.js';
    const n = t.replace(/(<script src="[^"]*lspod-designer-v5-safe\.js[^>]*><\/script>)/, '$1<script src="/__lx/' + d + '" defer></script>'); if (n === t) throw new Error('Anker fehlt: HTTP ' + a.status() + ' ' + r.request().url() + ' ' + t.length + ' ' + t.slice(0, 200));
    await r.fulfill({ response: a, body: n }); });
  const s = await c.newPage(); s.setDefaultTimeout(12000); const err = []; s.on('pageerror', e => err.push(e.message.slice(0, 160))); s.on('dialog', d => d.accept());
  const d = s.locator('.lspod-designer-v6');
  const oeffnen = async (u, leeren = true) => { await s.goto('https://luxestyle.ch/products/' + u, { waitUntil: 'load', timeout: 60000 }); if (leeren) { await s.evaluate(() => { window.LSPOD6.editors.forEach(e => (e.api || e).st && Object.keys((e.api || e).st.ebenen).forEach(k => (e.api || e).st.ebenen[k].slice().forEach(x => (e.api || e).entfernen(x.id)))); }); }
    await s.waitForTimeout(1500); const nb = s.locator('button:has-text("Nur notwendige")').first(); if (await nb.isVisible().catch(() => 0)) await nb.tap(); };
  const api = f => s.evaluate(f); // nur Lesen und Druckdatei; bedient wird über die Knöpfe
  const text = async t => { await d.locator('button:has-text("Text")').first().tap(); const ta = d.locator('textarea.lsp6-text'); await ta.waitFor({ state: 'visible' }); await ta.fill(t); await s.waitForTimeout(400); };
  const foto = async () => { const n = hoch.length; await d.locator('input[type=file]').first().setInputFiles(MOTIV); for (let i = 0; i < 60 && hoch.length <= n; i++) await s.waitForTimeout(100); await s.waitForTimeout(900); };
  const stand = () => api(() => { const e = window.LSPOD6.editors[0], a = e.api || e; return a.st.ebenen[a.st.aktiv].map(x => x.type === 'text' ? 'T:' + x.text + ':' + x.color : x.type + (x.id === a.st.sel ? '*' : '')); });
  // Druckdatei bauen und mit derselben Datei ohne Texte vergleichen: wie viele Pixel verändert der Text?
  const druck = () => api(async () => { const e = window.LSPOD6.editors[0], a = e.api || e, id = a.st.aktiv, alle = a.st.ebenen[id];
    const px = async () => { const bl = await a.druckdateiErzeugen(id, { skala: 0.4 }); if (!bl) return null; const bm = await createImageBitmap(bl), k = document.createElement('canvas'); k.width = bm.width; k.height = bm.height; const x = k.getContext('2d', { willReadFrequently: true }); x.drawImage(bm, 0, 0); return x.getImageData(0, 0, k.width, k.height).data; };
    const voll = await px(); if (!voll) return { leer: true }; a.st.ebenen[id] = alle.filter(x => x.type !== 'text'); let ohne; try { ohne = await px(); } finally { a.st.ebenen[id] = alle; }
    let anders = 0, tinte = 0; for (let i = 0; i < voll.length; i += 4) { if (voll[i + 3] > 20) tinte++; const o = ohne ? [ohne[i], ohne[i + 1], ohne[i + 2], ohne[i + 3]] : [0, 0, 0, 0]; if (Math.abs(voll[i] - o[0]) + Math.abs(voll[i + 1] - o[1]) + Math.abs(voll[i + 2] - o[2]) + Math.abs(voll[i + 3] - o[3]) > 60) anders++; }
    const h = await crypto.subtle.digest('SHA-256', voll); return { textPixel: anders, tinte, sha: [...new Uint8Array(h)].slice(0, 6).map(x => x.toString(16).padStart(2, '0')).join('') }; });
  const knopf = t => d.locator('button', { hasText: t }).first(); const tap = async l => { await l.scrollIntoViewIfNeeded(); await l.tap(); await s.waitForTimeout(500); };
  const chip = async t => tap(d.locator('.lsp6-layers .lsp6-chip', { hasText: t }).first());
  const neu = modus !== 'alt';
  try {
    await oeffnen(ziel); const v = await api(() => window.LSPOD6.version); L('Fassung', v); P('Fassung', neu === /lx1$/.test(v)); P('ein Editor', await d.locator('.lsp6-cta').count() === 1);
    const dunkel = process.env.DUNKEL === '1';
    await text('Für Oma'); let st = await stand(); L('Vorgabe', st); P('Vorgabefarbe', st[0].endsWith(neu && dunkel ? '#ffffff' : '#111111'));
    L('nur Text', await druck());
    await foto(); st = await stand(); const dr = await druck(); L('Text dann Foto', [st, dr]); P(neu ? 'Text sichtbar' : 'Fehler 1 nachgestellt (Text weg)', neu ? dr.textPixel > 500 : dr.textPixel === 0); P('Foto gewählt', st.includes('image*'));
    await d.locator('.lsp6-stage').first().scrollIntoViewIfNeeded(); await s.waitForTimeout(300);
    const oben = await api(() => { const k = [...document.querySelectorAll('.lsp6-layer')].map(x => ({ x, z: +getComputedStyle(x).zIndex || 0, t: !x.querySelector('img') })).sort((a, b) => a.z - b.z); return k[k.length - 1].t; });
    P(neu ? 'Bühne: Text liegt am Bildschirm über dem gewählten Foto' : 'Bühne: Foto deckt Text zu', oben === neu); await s.screenshot({ path: `${BILDER}/${modus}-${kurz}-editor.png` });
    // Kaufweg bis zum Warenkorb; die hochgeladene Datei ist die verbindliche Druckdatei
    const vor = hoch.length; await d.locator('.lsp6-cta').first().tap(); await s.locator('.lsp6-review-accept').waitFor({ timeout: 40000 }); await s.waitForTimeout(1200); await s.screenshot({ path: `${BILDER}/${modus}-${kurz}-pruefen.png` });
    const pruef = await api(async () => { const i = document.querySelector('[data-review-print]'); return (await (await fetch(i.src)).blob()).size; });
    await s.locator('.lsp6-review-accept').tap(); await s.locator('.lsp6-review-confirm').tap(); const imKorb = await s.waitForURL(/\/cart/, { timeout: 60000 }).then(() => true).catch(() => false); await s.waitForTimeout(1500);
    const korb = await s.evaluate(() => fetch('/cart.js').then(r => r.json())); const pr = korb.items[0]?.properties || {}; const url = Object.values(pr).find(x => /lxtest\/\d+\.png/.test(x)); const datei = url ? hoch[+/lxtest\/(\d+)/.exec(url)[1]] : null;
    if (datei) fs.writeFileSync(`${BILDER}/${modus}-${kurz}-druckdatei.png`, datei); P('Warenkorb mit Druckdatei = geprüfte Datei', imKorb && korb.item_count === 1 && datei && datei.length === pruef, JSON.stringify([korb.items[0]?.variant_title, datei?.length, pruef]));
    await s.evaluate(() => fetch('/cart/clear.js', { method: 'POST' })); P('Warenkorb geleert', await s.evaluate(() => fetch('/cart.js').then(r => r.json()).then(j => j.item_count)) === 0);
    if (umfang === 'voll') {
      await oeffnen(ziel); await foto(); L('nur Foto', await druck()); await text('Für Oma'); st = await stand(); const ft = await druck(); L('Foto dann Text', [st, ft]); P('Text über Foto', st[1]?.startsWith('T') && ft.textPixel > 500);
      await oeffnen(ziel); await foto(); await s.evaluate(() => 0); await foto(); st = await stand(); L('zwei Fotos', [st, (await druck()).sha]); P('zweites Foto oben', st.length === 2 && st[1] === 'image*');
      await oeffnen(ziel); await foto(); await text('A'); await foto(); st = await stand(); L('Foto, Text, Foto', st); P('Reihenfolge', neu ? st[1] === 'image*' && st[2].startsWith('T') : st[2] === 'image*');
      if (neu) {
        await oeffnen(ziel); await text('Für Oma'); await foto(); await tap(knopf('↑ Vorne')); let x = await druck(); P('↑ Vorne deckt Text zu (wie bisher)', x.textPixel === 0 && (await stand())[1] === 'image*'); await tap(knopf('↓ Hinten')); x = await druck(); P('↓ Hinten zeigt Text', x.textPixel > 500);
        await tap(d.locator('.lsp6-layers button[aria-label="Nach oben"]')); P('▲', (await stand())[1] === 'image*'); await tap(d.locator('.lsp6-layers button[aria-label="Nach unten"]')); P('▼', (await stand())[0] === 'image*');
        await tap(knopf('Rückgängig')); P('Rückgängig', (await stand())[1].startsWith('image')); await tap(knopf('Wiederholen')); P('Wiederholen', (await stand())[0].startsWith('image'));
        await chip('Bild'); const vorher = (await druck()).sha; if (!(await knopf('S/W').isVisible())) await tap(d.locator('button[aria-expanded="false"]', { hasText: /Filter/ }).first()); await tap(knopf('S/W')); await s.waitForTimeout(2500); const sw = (await druck()).sha; await tap(knopf('Zurücksetzen')); await s.waitForTimeout(2500); const zu = await druck(); P('S/W + ↺ Zurücksetzen', sw !== vorher && zu.textPixel > 500 && (await stand())[0].startsWith('image'), [vorher, sw, zu.sha].join(' '));
        await s.waitForTimeout(1200); const a = await stand(); await oeffnen(ziel, false); await s.waitForTimeout(1500); const e = await stand(); P('Entwurf nach Neuladen: gleiche Reihenfolge', a.map(q => q.replace('*', '')).join() === e.map(q => q.replace('*', '')).join(), JSON.stringify(e));
      }
      // Variantenwechsel über die Farbknöpfe der Seite
      const farbe = async f => { await s.locator(`.lx-bildwahl__knopf[data-wert="${f}"]`).tap(); await s.waitForTimeout(2500); };
      if (await s.locator('input[value="Schwarz"]').count()) {
        await oeffnen(ziel); await text('Weiss-T'); await farbe('Schwarz'); P('gesetzter Text bleibt beim Wechsel', (await stand())[0] === 'T:Weiss-T:#111111');
        await text('Dunkel-T'); st = await stand(); L('neuer Text auf Schwarz', st); P('neuer Text auf Schwarz', st[1].endsWith(neu ? '#ffffff' : '#111111')); await s.screenshot({ path: `${BILDER}/${modus}-${kurz}-schwarz.png` });
        await d.locator('.lsp6-sw[data-c="#c1922f"]').tap(); await farbe('Marineblau'); await text('Blau-T'); st = await stand(); P('gewählte Farbe bleibt', st[1].endsWith('#c1922f')); P('neuer Text auf Marineblau', st[2].endsWith(neu ? '#ffffff' : '#111111'));
        await farbe('Weiss'); await text('Hell-T'); st = await stand(); L('zurück auf Weiss', st); P('neuer Text auf Weiss dunkel, Rest unverändert', st[3].endsWith('#111111') && st[2].endsWith(neu ? '#ffffff' : '#111111'));
      }
    }
    P('keine Browserfehler', err.length === 0, err.join(' | '));
  } catch (e) { P('ABBRUCH', false, e.message.slice(0, 400)); await s.screenshot({ path: `${BILDER}/${modus}-${kurz}-fehl.png` }).catch(() => {}); await s.evaluate(() => fetch('/cart/clear.js', { method: 'POST' })).catch(() => {}); }
  await c.close();
}
await b.close(); console.log(schlecht ? `${schlecht} FEHL` : 'ALLES OK'); process.exit(schlecht ? 1 : 0);
