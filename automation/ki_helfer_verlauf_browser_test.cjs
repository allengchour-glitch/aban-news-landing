// Browsertest «Verlauf auf allen Geräten» (Playwright, Server als Attrappe mit gemeinsamem Speicher für zwei «Geräte»).
// Start: python3 -m http.server 8765 im Repo, dann node automation/ki_helfer_verlauf_browser_test.cjs
const { chromium } = require('playwright');
const KEY = 'kh_' + 'a'.repeat(30);
(async () => {
  const b = await chromium.launch(); let n = 0, fehler = 0;
  const ok = (c, m) => { if (c) n++; else { fehler++; console.error('FEHLER', m); } };
  const server = { sync: false, liste: [], posts: [] };
  async function geraet(w) {
    const ctx = await b.newContext({ viewport: { width: w, height: 900 } });
    await ctx.addInitScript(k => localStorage.setItem('ki-helfer-schluessel', k), KEY);
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    await p.route('**/api/helfer-profil', r => r.fulfill({ json: { ok: true, plan: 'pro', planName: 'Pro', aufgaben: ['offerte', 'mail', 'nachfassen', 'einwand', 'bewertung', 'social', 'ueberarbeiten'], limit: 600, genutzt: 1, status: 'active', aktiv: true, profil: { firma: 'Test AG' }, bausteine: [] } }));
    await p.route('**/api/helfer-run', async r => { await new Promise(res => setTimeout(res, 400)); await r.fulfill({ json: { ok: true, text: 'Entwurf ' + JSON.parse(r.request().postData()).text, genutzt: 2 } }); });
    await p.route('**/api/helfer-verlauf', async r => {
      const q = r.request();
      if (q.method() === 'POST') {
        const body = JSON.parse(q.postData()); server.posts.push(body);
        if (typeof body.sync === 'boolean') { server.sync = body.sync; if (!body.sync) server.liste = []; }
        if (body.leeren) server.liste = [];
        if (body.bewerten && server.sync) { const e = server.liste.find(x => x.t === body.bewerten.t); if (e) e.g = body.bewerten.g ? 1 : 0; else { await r.fulfill({ status: 404, json: { ok: false, fehler: 'Eintrag nicht gefunden.' } }); return; } }
        if (body.eintrag && server.sync) { const vorh = server.liste.find(e => e.t === body.eintrag.t); body.eintrag.g = vorh ? vorh.g : 0; } if (body.eintrag && server.sync) server.liste = [body.eintrag, ...server.liste.filter(e => e.t !== body.eintrag.t)].sort((x, y) => y.t - x.t).slice(0, 30);
      }
      await r.fulfill({ json: { ok: true, sync: server.sync, eintraege: server.sync ? server.liste : [] } });
    });
    await p.goto('http://localhost:8765/ki-helfer-app.html', { waitUntil: 'networkidle' });
    await p.waitForSelector('#arbeitsplatz:not([hidden])');
    return { p, ctx, errs };
  }
  async function entwurf(p, text) {
    await p.click('.kh-menue button[data-ziel=mail]');
    await p.fill('#w-text', text); await p.click('#werkzeug .kh-los');
    await p.waitForFunction(t => document.querySelector('#werkzeug .kh-ausgabe').textContent.includes(t), 'Entwurf ' + text);
  }
  for (const w of [390, 1440]) {
    server.sync = false; server.liste = []; server.posts = [];
    const A = await geraet(w);
    await A.p.click('.kh-menue button[data-ziel=verlauf]');
    ok(!(await A.p.isChecked('#verlauf-sync')), w + ': Schalter anfangs aus');
    ok((await A.p.textContent('#verlauf-hinweis')).includes('nur in diesem Browser'), w + ': Hinweis «nur in diesem Browser»');
    await entwurf(A.p, 'lokal eins mit genug Text');
    ok(!server.posts.some(x => x.eintrag), w + ': ohne Einwilligung geht nichts an den Server');
    ok(!(await A.p.isVisible('#gut-merken')) && !(await A.p.isVisible('#gut-hinweis')), w + ': ohne eingeschalteten Verlauf gibt es kein Loben');
    await A.p.click('.kh-menue button[data-ziel=verlauf]');
    ok((await A.p.$$('#verlauf button')).length === 1, w + ': lokaler Eintrag sichtbar');
    // einschalten: lokaler Eintrag wandert mit
    await A.p.click('#verlauf-sync'); await A.p.waitForTimeout(500);
    ok(server.sync === true, w + ': Server hat Einwilligung');
    ok(server.liste.length === 1 && server.liste[0].i === 'lokal eins mit genug Text', w + ': lokaler Verlauf hochgeladen');
    ok((await A.p.textContent('#verlauf-hinweis')).includes('allen deinen Geräten'), w + ': Hinweis nennt alle Geräte');
    ok(await A.p.evaluate(() => localStorage.getItem('ki-helfer-verlauf') === null), w + ': lokale Kopie entfernt');
    await entwurf(A.p, 'synchron zwei mit genug Text'); await A.p.waitForTimeout(300);
    ok(server.liste.length === 2 && server.liste[0].i === 'synchron zwei mit genug Text', w + ': neuer Entwurf auf dem Server, neuester vorn');
    // Lernen: «Gut, merken» nur bei eingeschaltetem Verlauf, wirkt auf den richtigen Eintrag
    ok(await A.p.isVisible('#gut-merken'), w + ': «Gut, merken» sichtbar bei eingeschaltetem Verlauf');
    await A.p.click('#gut-merken'); await A.p.waitForTimeout(300);
    ok(server.liste[0].g === 1 && server.liste[1].g === 0, w + ': nur der neueste Entwurf ist gelobt');
    ok((await A.p.textContent('#gut-merken')).includes('Gemerkt') && (await A.p.getAttribute('#gut-merken', 'aria-pressed')) === 'true', w + ': Knopf zeigt «Gemerkt»');
    await A.p.click('.kh-menue button[data-ziel=verlauf]');
    ok((await A.p.textContent('#verlauf button:first-child')).startsWith('★'), w + ': Stern im Verlauf');
    // zweites Gerät sieht alles
    const B = await geraet(w);
    await B.p.click('.kh-menue button[data-ziel=verlauf]');
    ok((await B.p.$$('#verlauf button')).length === 2, w + ': zweites Gerät sieht beide Einträge');
    ok(await B.p.isChecked('#verlauf-sync'), w + ': Schalter am zweiten Gerät an');
    ok((await B.p.textContent('#verlauf button:first-child')).startsWith('★') && !(await B.p.textContent('#verlauf button:nth-child(2)')).startsWith('★'), w + ': Stern am zweiten Gerät nur beim gelobten Eintrag');
    // Eintrag öffnen
    await B.p.click('#verlauf button:first-child');
    ok(await B.p.isVisible('#gut-merken') && (await B.p.getAttribute('#gut-merken', 'aria-pressed')) === 'true', w + ': geöffneter gelobter Eintrag zeigt «Gemerkt»');
    await B.p.click('#gut-merken'); await B.p.waitForTimeout(300);
    ok(server.liste[0].g === 0 && (await B.p.getAttribute('#gut-merken', 'aria-pressed')) === 'false', w + ': Loben zurücknehmen');
    ok((await B.p.inputValue('#w-text')) === 'synchron zwei mit genug Text', w + ': Klick auf Eintrag füllt das Textfeld');
    // leeren
    await B.p.click('.kh-menue button[data-ziel=verlauf]'); await B.p.click('#verlauf-leeren'); await B.p.waitForTimeout(300);
    ok(server.liste.length === 0 && server.sync === true, w + ': Leeren löscht auf dem Server, Schalter bleibt');
    await entwurf(B.p, 'drei mit genug Text'); await B.p.waitForTimeout(300);
    ok(await B.p.isVisible('#gut-merken') && (await B.p.getAttribute('#gut-merken', 'aria-pressed')) === 'false', w + ': neuer Entwurf beginnt ungelobt');
    await B.p.click('#werkzeug .kh-los'); await B.p.waitForTimeout(150);
    ok(!(await B.p.isVisible('#gut-merken')), w + ': während ein neuer Entwurf entsteht ist der Knopf weg');
    await B.p.waitForTimeout(500);
    // ausschalten
    await B.p.click('.kh-menue button[data-ziel=verlauf]'); await B.p.click('#verlauf-sync'); await B.p.waitForTimeout(500);
    await B.p.click('.kh-menue button[data-ziel=mail]');
    ok(!(await B.p.isVisible('#gut-merken')), w + ': Ausschalten blendet den Knopf aus');
    ok(server.sync === false && server.liste.length === 0, w + ': Ausschalten löscht den Server-Verlauf');
    ok((await B.p.textContent('#verlauf-meld')).includes('gelöscht'), w + ': Meldung zum Löschen');
    ok(await B.p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), w + ': kein seitliches Scrollen');
    ok(A.errs.length === 0 && B.errs.length === 0, w + ': keine Seitenfehler ' + A.errs.concat(B.errs).join('|'));
    if (w === 390) { await A.p.click('.kh-menue button[data-ziel=mail]'); await A.p.screenshot({ path: (process.env.TMPDIR || '/tmp') + '/lernen-390.png', fullPage: true }); await B.p.screenshot({ path: (process.env.TMPDIR || '/tmp') + '/verlauf-390.png', fullPage: true }); }
    await A.ctx.close(); await B.ctx.close();
  }
  await b.close(); console.log(`ok Browser-Prüfungen Verlauf: ${n}, Fehler ${fehler}`); process.exit(fehler ? 1 : 0);
})();
