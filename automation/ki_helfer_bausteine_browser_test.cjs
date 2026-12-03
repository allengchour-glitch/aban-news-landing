// Browsertest Textbausteine (Playwright, Server als Attrappe). Start: python3 -m http.server 8765 im Repo, dann node automation/ki_helfer_bausteine_browser_test.cjs
const { chromium } = require('playwright');
const KEY = 'kh_' + 'a'.repeat(30);
(async () => {
  const b = await chromium.launch(); let n = 0, fehler = 0;
  const ok = (c, m) => { if (c) n++; else { fehler++; console.error('FEHLER', m); } };
  for (const w of [390, 1440]) {
    const ctx = await b.newContext({ viewport: { width: w, height: 900 } });
    await ctx.addInitScript(k => localStorage.setItem('ki-helfer-schluessel', k), KEY);
    const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
    let bausteine = [{ titel: 'Zahlung', text: 'Zahlbar innert 30 Tagen netto.' }]; const posts = [];
    await p.route('**/api/helfer-profil', async r => {
      const q = r.request();
      if (q.method() === 'POST') { const body = JSON.parse(q.postData()); posts.push(body); if (body.bausteine) bausteine = body.bausteine.slice(0, 12); }
      await r.fulfill({ json: { ok: true, plan: 'pro', planName: 'Pro', aufgaben: ['offerte', 'mail', 'nachfassen', 'einwand', 'bewertung', 'social', 'ueberarbeiten'], limit: 600, genutzt: 1, status: 'active', aktiv: true, profil: { firma: 'Test AG' }, bausteine } });
    });
    await p.goto('http://localhost:8765/ki-helfer-app.html', { waitUntil: 'networkidle' });
    await p.waitForSelector('#arbeitsplatz:not([hidden])');
    // Werkzeug: Auswahl sichtbar, Einfügen an der Cursorposition
    await p.click('.kh-menue button[data-ziel=mail]');
    ok(await p.isVisible('#baustein-einfuegen'), w + ': Auswahl sichtbar bei vorhandenen Bausteinen');
    await p.fill('#w-text', 'AB');
    await p.evaluate(() => { const t = document.querySelector('#w-text'); t.focus(); t.setSelectionRange(1, 1); });
    await p.click('#baustein-in-text');
    ok(await p.inputValue('#w-text') === 'AZahlbar innert 30 Tagen netto.B', w + ': Baustein an Cursorposition eingefügt: ' + await p.inputValue('#w-text'));
    // Verwalten: hinzufügen
    await p.click('.kh-menue button[data-ziel=bausteine]');
    ok(await p.isVisible('#baustein-liste .kh-baustein'), w + ': Liste zeigt Baustein');
    await p.fill('#b-titel', 'Gruss'); await p.fill('#b-text', '<b>Herzlichen Dank</b>');
    await p.click('#baustein-form button[type=submit]'); await p.waitForTimeout(300);
    ok(posts.length === 1 && posts[0].bausteine.length === 2 && posts[0].profil === undefined, w + ': POST nur mit Bausteinen');
    ok((await p.$$('#baustein-liste .kh-baustein')).length === 2, w + ': zwei Bausteine in der Liste');
    ok(await p.inputValue('#b-titel') === '', w + ': Formular geleert');
    ok(!(await p.$('#baustein-liste b')), w + ': HTML im Baustein wird als Text gezeigt, nicht ausgeführt');
    ok((await p.textContent('#baustein-liste')).includes('<b>Herzlichen Dank</b>'), w + ': Text wörtlich sichtbar');
    // Löschen
    await p.click('#baustein-liste .kh-baustein:first-child button'); await p.waitForTimeout(300);
    ok((await p.$$('#baustein-liste .kh-baustein')).length === 1 && bausteine[0].titel === 'Gruss', w + ': richtiger Baustein gelöscht');
    await p.click('#baustein-liste .kh-baustein button'); await p.waitForTimeout(300);
    ok((await p.textContent('#baustein-liste')).includes('Noch keine'), w + ': leer: Hinweis');
    await p.click('.kh-menue button[data-ziel=mail]');
    ok(!(await p.isVisible('#baustein-einfuegen')), w + ': Auswahl versteckt ohne Bausteine');
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= innerWidth), w + ': kein seitliches Scrollen');
    ok(errs.length === 0, w + ': keine Seitenfehler ' + errs.join('|'));
    if (w === 390) { await p.click('.kh-menue button[data-ziel=bausteine]'); await p.screenshot({ path: (process.env.TMPDIR || '/tmp') + '/bausteine-390.png', fullPage: true }); }
    await ctx.close();
  }
  await b.close(); console.log(`ok Browser-Prüfungen Textbausteine: ${n}, Fehler ${fehler}`); process.exit(fehler ? 1 : 0);
})();
