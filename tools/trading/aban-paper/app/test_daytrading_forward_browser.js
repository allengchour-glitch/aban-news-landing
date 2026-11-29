// Browsergegenproben für Vorwärtskonten, Ausführung, Bericht und Verbindungsfehler.
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {spawn} = require('node:child_process');
const path = require('node:path');
const KEY = 'aban-daytrading-papier-v1', port = 8771;
const snapshot = fs.readFileSync(path.join(__dirname, 'strategie-vergleich.json'), 'utf8');
const server = spawn(process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'),
  [path.join(__dirname, 'daytrading_start.py'), '--kein-browser', '--ohne-umfeldquellen', '--port', String(port)], {stdio: 'ignore'});
let browser, failures = 0;
async function scenario(name, delayReport, check, initialPrices = {}) {
  if (process.env.FORWARD_CASE && !name.includes(process.env.FORWARD_CASE)) return;
  const context = await browser.newContext(), errors = [];
  const feed = {btc: 100, eth: 50, now: Math.floor(Date.now() / 60000) * 60000 + 59000, jump: false, ...initialPrices};
  let release;
  const gate = new Promise(r => {release = r;});
  await context.route(`http://127.0.0.1:${port}/strategie-vergleich.json`, async route => {
    if (delayReport) await gate;
    try {await route.fulfill({contentType: 'application/json', body: snapshot});} catch {}
  });
  await context.route('https://data-api.binance.vision/**', async route => {
    const u = new URL(route.request().url()), now = feed.now, price = u.searchParams.get('symbol') === 'BTCUSDT' ? feed.btc : feed.eth;
    let data;
    if (u.pathname.endsWith('bookTicker')) data = {bidPrice: String(price), askPrice: String(price + .01)};
    else if (u.pathname.endsWith('trades')) data = [{time: now}];
    else {const end = Math.floor(now / 60000) * 60000; data = Array.from({length: 60}, (_, i) => {
      const t = end - (60 - i) * 60000; const c = feed.jump && i === 59 ? price + 2 : price; return [t, c, c, c, c, 1, t + 59999]; });}
    await route.fulfill({contentType: 'application/json', body: JSON.stringify(data)});
  });
  if (process.env.FORWARD_OLD_UI) {
    const old = require('node:child_process').execFileSync('git', ['show', (process.env.FORWARD_OLD_UI === '1' ? '10908ad' : process.env.FORWARD_OLD_UI) + ':tools/trading/krypto_bot/daytrading_forward_ui.js'], {encoding:'utf8'});
    await context.route(`http://127.0.0.1:${port}/daytrading_forward_ui.js`, route => route.fulfill({contentType:'text/javascript', body:old}));
  }
  const page = await context.newPage(); page.on('pageerror', e => errors.push(e.message));
  try {
    await page.clock.setFixedTime(feed.now);
    await page.goto(`http://127.0.0.1:${port}`);
    await page.waitForFunction(() => !document.getElementById('long').disabled);
    await check(page, release, feed); assert.deepEqual(errors, []); console.log('OK ' + name);
  } catch (e) {failures++; console.error('FAIL ' + name + ': ' + e.message); console.error(await page.locator('#forward-status').textContent()); console.error(await page.evaluate(() => localStorage.getItem('aban-daytrading-forward-v1')));}
  finally {release(); await context.close();}
}
(async () => {
  for (let i = 0; i < 40; i++) {try {if ((await fetch(`http://127.0.0.1:${port}`)).ok) break;} catch {} await new Promise(r => setTimeout(r, 100));}
  browser = await chromium.launch({headless: true, executablePath: process.env.CHROMIUM_PATH || '/usr/bin/chromium', args: ['--no-sandbox']});
  const FK = 'aban-daytrading-forward-v1';
  await scenario('Vorwärtstest nur auf Wunsch, acht Konten, neue Signale erst mit späterer Quote', false, async (page, release, feed) => {
    await page.waitForFunction(() => !document.getElementById('forward-start').disabled);
    assert.equal(await page.evaluate(k => localStorage.getItem(k), FK), null);
    await page.locator('#forward-start').click();
    assert.equal(await page.locator('.forward-book').count(), 8);
    assert.ok(await page.evaluate(k => JSON.parse(localStorage.getItem(k)).books.every(b => !b.account.position), FK));
    feed.now += 3000; feed.jump = true;
    await page.clock.setFixedTime(feed.now);
    await page.waitForTimeout(5600); // neue Kerzen empfangen, Quote davor darf nicht handeln
    assert.ok(await page.evaluate(k => JSON.parse(localStorage.getItem(k)).books.every(b => !b.account.position), FK));
    feed.now += 1000; await page.clock.setFixedTime(feed.now);
    await page.waitForFunction(k => JSON.parse(localStorage.getItem(k)).books.filter(b => b.account.position).length === 6, FK, {timeout: 12000});
    const saved = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), FK);
    assert.equal(saved.books.filter(b => b.account.position).length, 6);
    assert.ok(saved.events.some(e => e.type === 'entry'));
    assert.equal(await page.locator('#position').textContent(), 'Keine offene Position.');
    await page.screenshot({path: '/tmp/daytrading-forward-desktop.png', fullPage: true});
    await page.reload();
    await page.waitForFunction(() => !document.getElementById('long').disabled);
    const restored = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), FK);
    assert.equal(restored.running, false); assert.equal(restored.books.filter(b => b.account.position).length, 6);
    await page.locator('#forward-stop').click();
    const stopped = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), FK);
    assert.ok(stopped.books.every(b => !b.account.position && !b.pendingClose));
    assert.equal(stopped.books.reduce((n, b) => n + b.totals.count, 0), 6);
    assert.ok(stopped.books.filter(b => b.totals.count).every(b => b.totals.fees > 0));
    await page.setViewportSize({width: 390, height: 844});
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
    await page.screenshot({path: '/tmp/daytrading-forward-mobile.png', fullPage: true});
  });
  await scenario('Einzelstrategie nutzt ebenfalls erst Quote nach Kerzenempfang', false, async (page, release, feed) => {
    await page.waitForFunction(() => !document.getElementById('auto').disabled);
    await page.locator('#auto').click();
    feed.now += 3000; feed.jump = true; await page.clock.setFixedTime(feed.now);
    await page.waitForTimeout(5600);
    assert.ok(await page.evaluate(k => !JSON.parse(localStorage.getItem(k) || '{}').position, KEY));
    feed.now += 1000; await page.clock.setFixedTime(feed.now);
    await page.waitForFunction(k => JSON.parse(localStorage.getItem(k) || '{}').position?.side === 'long', KEY, {timeout:12000});
  });
  await scenario('Gemeinsamer Stopp schließt Testbücher trotz Speicherfehler des manuellen Kontos', false, async (page, release, feed) => {
    // Gültige offene Papierbücher über den öffentlichen Rechenkern vorbereiten.
    await page.evaluate(async ({key, now}) => {
      const f = await import('/daytrading_forward.js'), c = await import('/daytrading_kern.js');
      const a = f.createArena(now); a.startedAt = now - 1000;
      const b = a.books[0]; b.account = c.open(c.start(), 'long', 100, 1, 2, {bid:100, ask:100.01, time:now}, now, {maxMinutes:15});
      b.account.position.symbol = b.symbol; b.account.position.strategy = b.strategy;
      localStorage.setItem(key, JSON.stringify(f.validateArena(a)));
    }, {key: FK, now: feed.now});
    await page.reload(); await page.waitForFunction(() => !document.getElementById('forward-stop').disabled);
    await page.evaluate(k => {
      const original = Storage.prototype.setItem;
      Storage.prototype.setItem = function(key, value) {if (key === k) throw Error('Speicher gezielt blockiert'); return original.call(this, key, value);};
    }, KEY);
    await page.locator('#halt').click();
    const a = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), FK);
    assert.equal(a.running, false); assert.equal(a.books[0].account.position, null); assert.equal(a.books[0].totals.count, 1);
    assert.match(await page.locator('#message').textContent(), /Speichern fehlgeschlagen/);
  });
  await scenario('Offline-Stopp bleibt vorgemerkt und wird nach Wiederverbindung ausgeführt', false, async (page, release, feed) => {
    // Gültige offene Papierbücher über den öffentlichen Rechenkern vorbereiten.
    await page.evaluate(async ({key, now}) => {
      const f = await import('/daytrading_forward.js'), c = await import('/daytrading_kern.js');
      const a = f.createArena(now); a.startedAt = now - 1000;
      const b = a.books[0]; b.account = c.open(c.start(), 'long', 100, 1, 2, {bid:100, ask:100.01, time:now}, now, {maxMinutes:15});
      b.account.position.symbol = b.symbol; b.account.position.strategy = b.strategy;
      localStorage.setItem(key, JSON.stringify(f.validateArena(a)));
    }, {key: FK, now: feed.now});
    await page.reload(); await page.waitForFunction(() => !document.getElementById('forward-stop').disabled);
    await page.context().setOffline(true); await page.waitForFunction(() => !navigator.onLine);
    await page.locator('#forward-stop').click();
    assert.equal(await page.evaluate(k => JSON.parse(localStorage.getItem(k)).books[0].pendingClose, FK), true);
    await page.context().setOffline(false);
    await page.waitForFunction(k => !JSON.parse(localStorage.getItem(k)).books[0].account.position, FK);
    assert.match(await page.locator('#forward-status').textContent(), /PAUSIERT/);
  });
  await scenario('Einzel-Ausstieg, Gesamtübersicht und exportierter Bericht mit Offline-Werten', false, async (page, release, feed) => {
    await page.evaluate(async ({key, now}) => {
      const f = await import('/daytrading_forward.js'), c = await import('/daytrading_kern.js');
      const a = f.createArena(now); a.startedAt = now - 1000;
      for (const b of a.books.filter(b => b.symbol === 'BTCUSDT' && ['cross','breakout'].includes(b.strategy))) {
        b.account = c.open(c.start(), 'long', 100, 1, 2, {bid:100,ask:100.01,time:now}, now, {maxMinutes:15});
        b.account.position.symbol = b.symbol; b.account.position.strategy = b.strategy;
      }
      localStorage.setItem(key, JSON.stringify(f.validateArena(a)));
    }, {key:FK, now:feed.now});
    await page.reload(); await page.waitForFunction(() => !document.getElementById('forward-start').disabled);
    await page.locator('#forward-start').click();
    assert.match(await page.locator('#forward-exposure').textContent(), /2 offen.*Long 200,00/);
    const other = await page.evaluate(k => JSON.parse(localStorage.getItem(k)).books[1], FK);
    await page.locator('button[data-close-book="BTCUSDT:cross"]').click();
    const state = await page.evaluate(k => JSON.parse(localStorage.getItem(k)), FK);
    assert.equal(state.books[0].account.position, null); assert.equal(state.running, true);
    assert.deepEqual(state.books[1], other); assert.equal(state.books[0].totals.count, 1);
    assert.match(await page.locator('#forward-exposure').textContent(), /1 offen.*Long 100,00/);
    assert.match(await page.locator('#forward-closed').textContent(), /1 Trades/);
    await page.locator('#forward-report').click();
    let report = JSON.parse(await page.locator('#forward-report-text').inputValue());
    assert.equal(report.books.length, 8); assert.ok(report.summary.net < 0); assert.equal(report.paperOnly, true);
    await page.context().setOffline(true); await page.waitForFunction(() => !navigator.onLine);
    await page.waitForFunction(() => document.getElementById('forward-net').textContent.includes('Nicht aktuell'));
    assert.match(await page.locator('[data-book="BTCUSDT:breakout"] strong').textContent(), /Bewertung ausgesetzt/);
    assert.equal(await page.locator('button[data-close-book="BTCUSDT:breakout"]').isDisabled(), true);
    await page.locator('#forward-report').click();
    report = JSON.parse(await page.locator('#forward-report-text').inputValue());
    assert.equal(report.summary.net, null); assert.equal(report.summary.unknownPositions, 1);
    const waiting = page.waitForEvent('download'); await page.locator('#forward-download').click();
    const download = await waiting;
    assert.equal(download.suggestedFilename(), 'vorwaertstest-bericht.json');
    assert.deepEqual(JSON.parse(fs.readFileSync(await download.path(), 'utf8')), report);
    await page.setViewportSize({width:390,height:844});
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  });
  await scenario('Offline zeigt offene Gewinne sofort als unbekannt', false, async (page, release, feed) => {
    await page.evaluate(async ({key, now}) => {
      const f = await import('/daytrading_forward.js'), c = await import('/daytrading_kern.js');
      const a = f.createArena(now); a.startedAt = now - 1000; const b = a.books[0];
      b.account = c.open(c.start(), 'long', 100, 1, 2, {bid:100,ask:100.01,time:now}, now, {maxMinutes:15});
      b.account.position.symbol = b.symbol; b.account.position.strategy = b.strategy;
      localStorage.setItem(key, JSON.stringify(f.validateArena(a)));
    }, {key:FK,now:feed.now});
    await page.reload(); await page.waitForFunction(() => !document.getElementById('forward-stop').disabled);
    assert.match(await page.locator('[data-book="BTCUSDT:cross"] strong').textContent(), /USDT netto/);
    await page.context().setOffline(true); await page.waitForFunction(() => !navigator.onLine);
    await page.waitForTimeout(100);
    assert.match(await page.locator('[data-book="BTCUSDT:cross"] strong').textContent(), /Bewertung ausgesetzt/);
  });
  await scenario('Fehlgeschlagener Verlaufsspeicher darf kein anschließendes Einstiegssignal ausführen', false, async (page, release, feed) => {
    await page.waitForFunction(() => !document.getElementById('forward-start').disabled);
    await page.locator('#forward-start').click();
    feed.now += 3000; feed.jump = true; await page.clock.setFixedTime(feed.now);
    await page.waitForTimeout(5600);
    const saved = await page.evaluate(k => localStorage.getItem(k), FK);
    await page.evaluate(k => {
      const original = Storage.prototype.setItem; let failed = false;
      Storage.prototype.setItem = function(key,value) {
        if (key === k && !failed) {failed = true; return;}
        return original.call(this,key,value);
      };
    },FK);
    feed.now += 1000; await page.clock.setFixedTime(feed.now);
    await page.waitForFunction(() => document.getElementById('forward-status').textContent.includes('gesperrt'), null, {timeout:12000});
    assert.equal(await page.evaluate(k => localStorage.getItem(k), FK), saved);
    assert.equal(await page.locator('#forward-start').isDisabled(), true);
  });
  await scenario('Tastaturfokus bleibt bei laufender Aktualisierung am Schließen-Knopf', false, async (page, release, feed) => {
    await page.evaluate(async ({key,now}) => {
      const f = await import('/daytrading_forward.js'), c = await import('/daytrading_kern.js');
      const a = f.createArena(now); a.startedAt = now - 240000;
      a.samples = [{time:now-180000,net:0},{time:now-120000,net:2},{time:now-60000,net:null},{time:now-10000,net:1}]; const b = a.books[0];
      b.account = c.open(c.start(), 'long', 100, 1, 2, {bid:100,ask:100.01,time:now}, now, {maxMinutes:15});
      b.account.position.symbol = b.symbol; b.account.position.strategy = b.strategy;
      localStorage.setItem(key,JSON.stringify(f.validateArena(a)));
    },{key:FK,now:feed.now});
    await page.reload(); await page.waitForFunction(() => !document.getElementById('forward-stop').disabled);
    const button = page.locator('button[data-close-book="BTCUSDT:cross"]');
    await button.focus(); await page.waitForTimeout(1300);
    assert.equal(await button.evaluate(b => document.activeElement === b), true);
    if (process.env.FORWARD_OLD_UI) return;
    assert.match(await page.locator('[data-book="BTCUSDT:cross"] [data-field="detail"]').textContent(), /Restzeit 15:00/);
    await page.waitForSelector('#forward-curve svg');
    assert.equal(await page.locator('#forward-curve polyline').count(), 2);
    assert.ok(await page.evaluate(k => JSON.parse(localStorage.getItem(k)).samples.some(p => p.net === null), FK));
    const saved = await page.evaluate(k => localStorage.getItem(k), FK);
    await page.locator('#forward-filter').selectOption('BTCUSDT');
    assert.equal(await page.locator('.forward-book:visible').count(), 4);
    await page.locator('#forward-filter').selectOption('ETHUSDT');
    assert.equal(await page.locator('.forward-book:visible').count(), 4);
    assert.equal(await page.locator('[data-book="BTCUSDT:cross"]').isHidden(), true);
    await page.locator('#forward-filter').selectOption('open');
    assert.equal(await page.locator('.forward-book:visible').count(), 1);
    assert.equal(await page.evaluate(k => localStorage.getItem(k), FK), saved);
    feed.now += 2000; await page.clock.setFixedTime(feed.now); await page.waitForTimeout(1100);
    assert.match(await page.locator('[data-book="BTCUSDT:cross"] [data-field="detail"]').textContent(), /Restzeit 14:58/);
    await page.locator('#forward-report').click();
    const report = JSON.parse(await page.locator('#forward-report-text').inputValue());
    assert.equal(report.limits.curveSamples, 720); assert.ok(report.arena.samples.length > 0);
    await page.locator('#forward-curve').screenshot({path:'/tmp/daytrading-nettoverlauf.png'});
    await page.reload(); await page.waitForSelector('#forward-curve svg');
    assert.ok(await page.evaluate(k => JSON.parse(localStorage.getItem(k)).samples.some(p => p.net === null), FK));
    assert.equal(await page.locator('.forward-book:visible').count(), 8);
    await page.setViewportSize({width:390,height:844});
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
  });
  if (failures) throw Error(failures + ' Vorwärts-Browserproben fehlgeschlagen.');
  console.log('Vorwärts-Browserproben bestanden; keine Börsenaufträge.');
})().catch(e => {console.error(e.message); process.exitCode = 1;}).finally(async () => {if (browser) await browser.close(); server.kill();});
