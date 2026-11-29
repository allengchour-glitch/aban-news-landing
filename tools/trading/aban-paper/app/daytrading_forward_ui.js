import {tradeQuality} from './daytrading_quality.js';
import {curveModel} from './daytrading_curve.js';
import {createArena, validateArena, armArena, pauseArena, stopArena, tickArenaQuote, tickArenaBars, closeArenaBook, arenaSummary, arenaReport, sampleArena} from './daytrading_forward.js';
import {STRATEGIES, FEE, pnl, signal} from './daytrading_kern.js';
import {liveQuote} from './daytrading_live.js';

// Anzeige und Speicherung; die Vorwärtsrechnung bleibt im reinen, separat geprüften Modul.
export function forwardPanel({canWrite, market, entryAvailable, environment = () => undefined, entryBlockReason = () => 'Seite oder Marktdaten nicht bereit.'}) {
  const $ = id => document.getElementById(id), key = 'aban-daytrading-forward-v1';
  const money = x => (Math.abs(x) < .005 ? 0 : x).toLocaleString('de-DE', {minimumFractionDigits: 2, maximumFractionDigits: 2});
  const price = x => x.toLocaleString('de-DE', {minimumFractionDigits:2, maximumFractionDigits:6});
  const stamp = t => new Date(t).toLocaleString('de-DE', {timeZone: 'Europe/Zurich'});
  let arena = createArena(Date.now()), healthy = true, error = '', journalSequence = -1;
  const barsReceivedAt = {}, views = new Map();
  let curveSignature = '';
  function commit(next) {
    if (!canWrite()) throw Error('Dieses Fenster besitzt die Kontosperre nicht.');
    if (!healthy) throw Error('Vorwärtstest nach Speicherfehler gesperrt.');
    if (next === arena) return;
    next = sampleArena(next, quotes(), Date.now(), navigator.onLine);
    validateArena(next);
    const raw = JSON.stringify(next);
    localStorage.setItem(key, raw);
    if (localStorage.getItem(key) !== raw) throw Error('Speicherung des Vorwärtstests nicht bestätigt.');
    arena = next;
  }
  function observe() {
    if (!canWrite() || !healthy || arena.startedAt === null) return;
    try {commit(sampleArena(arena, quotes(), Date.now(), navigator.onLine));} catch (e) {storageFailure(e);}
  }
  function storageFailure(e) {healthy = false; error = 'Vorwärtstest gesperrt: ' + e.message + ' Änderungen sind nicht als dauerhaft gesichert bestätigt.';}
  function pause(reason) {
    if (!canWrite() || !healthy || !arena.running) return;
    try {commit(pauseArena(arena, reason, Date.now()));} catch (e) {storageFailure(e);}
  }
  function restore() {
    if (!canWrite()) return;
    try {
      const raw = localStorage.getItem(key);
      if (raw) arena = validateArena(JSON.parse(raw));
      if (arena.running) commit(pauseArena(arena, 'Nach Neustart pausiert; bewusst fortsetzen.', Date.now()));
    } catch (e) {storageFailure(e);}
  }
  function readinessReason() {
    for (const symbol of ['BTCUSDT', 'ETHUSDT']) {
      try {
        const data = market(symbol); liveQuote(data.quote);
        if (!signal(data.rows || []).candle) return symbol.replace('USDT', '') + ': mindestens 22 aktuelle Minutenkerzen fehlen.';
        for (const b of arena.books.filter(b => b.symbol === symbol && b.account.position)) {
          if (!Number.isFinite(b.account.cash + pnl(b.account, data.quote))) throw Error('Position nicht bewertbar.');
        }
      } catch (e) {return symbol.replace('USDT', '') + ': ' + e.message;}
    }
    return '';
  }
  function ready() {return !readinessReason();}
  function quotes() {return Object.fromEntries(['BTCUSDT', 'ETHUSDT'].map(s => [s, market(s).quote]));}
  $('forward-books').onclick = event => {
    const button = event.target.closest('button[data-close-book]');
    if (!button || !canWrite() || !healthy || !navigator.onLine) return;
    const [symbol, strategy] = button.dataset.closeBook.split(':');
    let next;
    try {next = closeArenaBook(arena, symbol, strategy, market(symbol).quote);}
    catch (e) {error = e.message; render(); return;}
    try {commit(next); error = '';} catch (e) {storageFailure(e);}
    render();
  };
  $('forward-report').onclick = () => {
    if (!canWrite() || !healthy || arena.startedAt === null) return;
    try {
      const report = arenaReport(arena, quotes(), Date.now(), navigator.onLine);
      report.marketEnvironment = environment();
      report.tradeQuality = arena.books.map(b => ({symbol:b.symbol,strategy:b.strategy,...tradeQuality(b.account.trades)}));
      $('forward-report-text').value = JSON.stringify(report, null, 2);
      $('forward-report-area').hidden = false;
      $('forward-report-time').textContent = 'Momentaufnahme vom ' + stamp(Date.now()) + ' · enthält maximal 100 Trades je Konto und 250 Ereignisse. Text kann auch ohne Download kopiert werden.';
    } catch (e) {error = 'Bericht nicht erstellt: ' + e.message; render();}
  };
  $('forward-download').onclick = () => {
    const url = URL.createObjectURL(new Blob([$('forward-report-text').value], {type: 'application/json'}));
    const a = document.createElement('a'); a.href = url; a.download = 'vorwaertstest-bericht.json'; a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  function onQuote(symbol, q) {
    if (!canWrite() || !healthy || !navigator.onLine || arena.startedAt === null) return;
    let next;
    try {next = tickArenaQuote(arena, symbol, q, Date.now());}
    catch (e) {pause('Positionsbewertung ausgesetzt: ' + e.message); return;}
    try {commit(next); observe();} catch (e) {storageFailure(e); return;}
    if (!healthy || !arena.running) return;
    if (!entryAvailable() || !ready()) {pause('Einstiege ausgesetzt: Seite oder Marktdaten nicht bereit.'); return;}
    // Erst eine nach Empfang der Kerzen angeforderte Quote darf das neue Signal ausführen.
    if (!(q.bookRequestedAt > barsReceivedAt[symbol])) return;
    try {
      next = tickArenaBars(arena, symbol, market(symbol).rows, q, Date.now());
      if (next !== arena) for (const book of next.books) {
        const previous = arena.books.find(b => b.symbol === book.symbol && b.strategy === book.strategy);
        if (book.account.position && !previous.account.position) {const snapshot = environment(); if (snapshot) book.account.position.environment = snapshot;}
      }
    }
    catch (e) {pause('Signale ausgesetzt: ' + e.message); return;}
    try {commit(next);} catch (e) {storageFailure(e);}
  }
  function onBars(symbol) {barsReceivedAt[symbol] = Date.now();}
  function stop() {
    if (!canWrite() || !healthy || arena.startedAt === null) return;
    try {commit(stopArena(arena, Date.now()));} catch (e) {storageFailure(e); return;}
    if (!navigator.onLine) return;
    for (const symbol of ['BTCUSDT', 'ETHUSDT']) {
      try {liveQuote(market(symbol).quote); onQuote(symbol, market(symbol).quote);} catch {}
    }
  }
  $('forward-start').onclick = () => {
    if (!canWrite() || !healthy || !entryAvailable() || !ready()) return;
    const markets = Object.fromEntries(['BTCUSDT', 'ETHUSDT'].map(s => [s, market(s)]));
    let next;
    try {next = armArena(arena, markets, Date.now());}
    catch (e) {error = e.message; render(); return;}
    try {commit(next); error = '';} catch (e) {storageFailure(e);}
    render();
  };
  $('forward-pause').onclick = () => {pause('Vom Benutzer pausiert. Offene Testpositionen werden weiter überwacht.'); render();};
  $('forward-stop').onclick = () => {stop(); render();};
  function text(node, value) {if (node.textContent !== value) node.textContent = value;}
  function applyFilter() {
    const filter = $('forward-filter').value; let shown = 0;
    for (const b of arena.books) {
      const v = views.get(b.symbol + ':' + b.strategy); if (!v) continue;
      const visible = filter === 'all' || (filter === 'open' ? !!b.account.position : b.symbol === filter);
      v.card.hidden = !visible; shown += visible ? 1 : 0;
    }
    text($('forward-filter-count'), arena.startedAt === null ? 'Konten erscheinen nach dem Start.' : shown + ' von 8 Konten angezeigt. Filter ändern keine Handelsregeln.');
  }
  $('forward-filter').onchange = applyFilter;
  function renderCurve() {
    const target = $('forward-curve'), width = Math.max(360, Math.round(target.clientWidth));
    const samples = arena.samples || [], signature = JSON.stringify(samples) + ':' + width;
    if (signature === curveSignature) return;
    curveSignature = signature; target.replaceChildren();
    const model = curveModel(samples), known = samples.filter(p => p.net !== null);
    if (!known.length) {
      const empty = document.createElement('div'); empty.className = 'chart-placeholder';
      empty.textContent = arena.startedAt === null ? 'Dein Nettoverlauf erscheint nach dem Start.' : 'Warte auf vollständig bewertbare Kurse.'; target.append(empty);
      text($('forward-curve-status'), 'Noch keine vollständig bewertete Beobachtung. Es werden keine vergangenen Werte erfunden.'); return;
    }
    const svgNS = 'http://www.w3.org/2000/svg';
    const element = (tag, attrs = {}) => {const el = document.createElementNS(svgNS, tag); for (const [key, value] of Object.entries(attrs)) el.setAttribute(key, String(value)); return el;};
    const x = value => 14 + (value - 20) / 560 * (width - 90), y = value => 30 + (value - 30) / 140 * 145;
    const svg = element('svg', {viewBox: '0 0 ' + width + ' 220', role: 'img', 'aria-label': 'Beobachtetes Netto aller acht Papierkonten in USDT. Unterbrechungen sind Datenlücken.'});
    const defs = element('defs'), gradient = element('linearGradient', {id:'netto-fill',x1:0,y1:0,x2:0,y2:1});
    gradient.append(element('stop',{offset:'0%','stop-color':'#8ab9ff','stop-opacity':'.2'}),element('stop',{offset:'100%','stop-color':'#8ab9ff','stop-opacity':'.015'})); defs.append(gradient); svg.append(defs);
    for (const lineY of [30,66,103,139,175]) svg.append(element('line',{x1:14,x2:width-70,y1:lineY,y2:lineY,stroke:'#243346','stroke-dasharray':'3 6'}));
    svg.append(element('line', {x1:14,x2:width-70,y1:y(model.zeroY),y2:y(model.zeroY),stroke:'#8c9db3','stroke-dasharray':'5 5'}));
    for (const segment of model.segments) {
      const points = segment.map(p => x(p.x) + ',' + y(p.y)).join(' ');
      if (segment.length > 1) {
        svg.append(element('polygon',{points:x(segment[0].x)+','+y(model.zeroY)+' '+points+' '+x(segment.at(-1).x)+','+y(model.zeroY),fill:'url(#netto-fill)'}));
        svg.append(element('polyline', {points,fill:'none',stroke:'#8ab9ff','stroke-width':2.3,'stroke-linejoin':'round','stroke-linecap':'round'}));
      }
      for (const p of segment) {
        const dot = element('circle', {cx:x(p.x),cy:y(p.y),r:3,fill:p.net < 0 ? '#ff8b9c' : '#58e2b0'});
        const title = element('title'); title.textContent = stamp(p.time) + ' · ' + money(p.net) + ' USDT netto'; dot.append(title); svg.append(dot);
      }
    }
    for (const [value,lineY] of [[model.high,30],[model.low,175]]) {
      const label = element('text',{x:width-4,y:lineY+4,fill:'#9aadc4','font-size':10,'text-anchor':'end'}); label.textContent = money(value); svg.append(label);
    }
    for (const [time, lineX, anchor] of [[model.from,14,'start'],[model.to,width-70,'end']]) {
      const label = element('text', {x:lineX,y:210,fill:'#9aadc4','font-size':10,'text-anchor':anchor});
      label.textContent = new Date(time).toLocaleTimeString('de-DE', {timeZone:'Europe/Zurich',hour:'2-digit',minute:'2-digit'}); svg.append(label);
    }
    target.append(svg);
    const last = samples.at(-1);
    text($('forward-curve-status'), known.length + ' gespeicherte Messpunkte · Spanne mit Null-Linie: ' + money(model.low) + ' bis ' + money(model.high) + ' USDT · von ' + stamp(model.from) + ' bis ' + stamp(last.time) + (last.net === null ? ' (Bewertung unbekannt)' : ''));
  }
  function render() {
    if (arena.running && (!entryAvailable() || !ready())) pause('Keine neuen Einstiege: Seite oder aktuelle Daten fehlen.');
    const pending = arena.books.filter(b => b.pendingClose).length;
    $('forward-start').disabled = !canWrite() || !healthy || arena.running || pending > 0 || !entryAvailable() || !ready();
    $('forward-start').textContent = arena.startedAt === null ? 'Alle 4 Strategien live testen' : 'Vorwärtstest fortsetzen';
    $('forward-pause').disabled = !canWrite() || !healthy || !arena.running;
    $('forward-stop').disabled = !canWrite() || !healthy || arena.startedAt === null || (!arena.running && !arena.books.some(b => b.account.position));
    let status = arena.startedAt === null ? 'Startbereit, sobald aktuelle Kurse und Kerzen beider Märkte vorliegen.' :
      (arena.running ? 'LÄUFT' : 'PAUSIERT') + ' · seit ' + stamp(arena.startedAt);
    if (!arena.running && arena.startedAt !== null) {
      const last = arena.events.find(e => ['pause', 'stop'].includes(e.type));
      if (last) status += ' · ' + last.message;
    }
    if (!entryAvailable()) status += ' · Neue Einstiege gesperrt: ' + entryBlockReason();
    else if (!ready()) status += ' · ' + readinessReason();
    if (pending) status = pending + ' Schließungen vorgemerkt. Warte auf gültige Kurse.';
    if (error) status = error;
    if (!canWrite()) status = 'Steuerung im Hauptfenster; hier keine eigenen Testkonten gestartet.';
    $('forward-status').textContent = status;
    $('forward-status').className = !healthy || pending ? 'note loss' : arena.running ? 'note gain' : 'note';
    $('forward-report').disabled = !canWrite() || !healthy || arena.startedAt === null;
    let overview;
    try {overview = arenaSummary(arena, quotes(), Date.now(), navigator.onLine).summary;} catch {}
    const net = overview?.net;
    $('forward-net').textContent = net == null ? 'Nicht aktuell bewertbar' : money(net) + ' USDT';
    $('forward-net').className = net == null || net === 0 ? 'mut' : net > 0 ? 'gain' : 'loss';
    $('forward-exposure').textContent = overview ? overview.openPositions + ' offen · Long ' + money(overview.longAmount) + ' / Short ' + money(overview.shortAmount) + ' USDT' : '—';
    $('forward-fees').textContent = overview ? money(overview.bookedFees) + ' USDT' : '—';
    $('forward-closed').textContent = overview ? overview.closedTrades + ' Trades · ' + money(overview.closedNet) + ' USDT realisiert' + (overview.manualExits ? ' · ' + overview.manualExits + ' manuelle Ausstiege' : '') : '—';
    if (overview?.net === null) observe();
    renderCurve();
    if (arena.startedAt !== null) for (const b of arena.books) {
      const id = b.symbol + ':' + b.strategy;
      let v = views.get(id);
      if (!v) {
        const card = document.createElement('article'); card.className = 'forward-book'; card.dataset.book = id;
        const node = (tag, name, className = '') => {const el = document.createElement(tag); el.className = className; el.dataset.field = name; card.append(el); return el;};
        v = {card, heading: node('h3', 'heading'), position: node('p', 'position', 'mut'), result: node('strong', 'result'),
          stats: node('p', 'stats', 'mut'), quality: node('p', 'quality', 'mut'), detail: node('p', 'detail', 'mut'), reason: node('p', 'reason', 'decision'),
          button: node('button', 'close'), hint: node('small', 'hint')};
        v.button.dataset.closeBook = id; v.button.textContent = 'Diese Position schließen';
        v.button.setAttribute('aria-label', b.symbol.replace('USDT', '') + ' · ' + STRATEGIES[b.strategy] + ': Position schließen');
        $('forward-books').append(card); views.set(id, v);
      }
      v.card.dataset.side = b.account.position?.side || 'flat';
      text(v.heading, b.symbol.replace('USDT', '') + ' · ' + STRATEGIES[b.strategy]);
      text(v.position, b.account.position ? b.account.position.side.toUpperCase() + ' · ' + money(b.account.position.amount) + ' Papier-USDT' : 'Keine offene Testposition');
      let net = b.account.cash - 10000, valued = !b.account.position;
      if (b.account.position) try {
        if (!navigator.onLine) throw Error('Offline.');
        const q = market(b.symbol).quote; liveQuote(q); net += pnl(b.account, q); valued = Number.isFinite(net);
      } catch {valued = false;}
      v.result.className = !valued || Math.abs(net) < .005 ? 'mut' : net > 0 ? 'gain' : 'loss';
      text(v.result, valued ? money(net) + ' USDT netto' : 'Bewertung ausgesetzt');
      const fees = b.totals.fees + (b.account.position ? b.account.position.amount * FEE : 0);
      text(v.stats, b.totals.count + ' Trades · ' + money(fees) + ' Gebühren · ' + (b.totals.count ? Math.round(b.totals.wins / b.totals.count * 100) + ' % Treffer' : 'noch keine Trefferquote') + ' · max. beobachteter Rückgang ' + (b.totals.drawdown * 100).toFixed(2).replace('.', ',') + ' %' + (b.totals.manualExits ? ' · manuell beeinflusst (' + b.totals.manualExits + ' Ausstiege)' : ''));
      try {
        const q = tradeQuality(b.account.trades);
        text(v.quality, q.count ? 'Letzte ' + q.count + ' Abschlüsse · Ø netto ' + money(q.meanNet) + ' USDT · Profitfaktor ' + (q.profitFactor === null ? '—' : money(q.profitFactor)) + ' · Kostenstress ' + (q.stressNet === null ? 'unbekannt' : money(q.stressNet) + ' USDT') : 'Qualitätsstatistik wartet auf Abschlüsse.');
      } catch {text(v.quality, 'Qualitätsstatistik nicht berechenbar.');}
      text(v.reason, b.pendingClose ? 'Schließung wartet auf frischen Kurs.' : b.lastDecision);
      v.button.hidden = v.hint.hidden = !b.account.position;
      if (b.account.position) {
        const p = b.account.position;
        const remaining = p.maxMinutes ? Math.max(0, Math.ceil((p.time + p.maxMinutes * 60000 - Date.now()) / 1000)) : null;
        const timer = remaining === null ? 'kein Zeitlimit' : remaining ? 'Restzeit ' + Math.floor(remaining / 60) + ':' + String(remaining % 60).padStart(2, '0') : 'Zeitlimit erreicht · Schließung benötigt frischen Kurs';
        text(v.detail, 'Einstieg ' + price(p.entry) + ' · Stop ' + price(p.stop) + ' · Ziel ' + price(p.target) + ' · ' + timer);
        let fresh = false; try {const q = liveQuote(market(b.symbol).quote); fresh = navigator.onLine && q.bookRequestedAt >= p.time;} catch {}
        v.button.disabled = !canWrite() || !healthy || !fresh || b.pendingClose;
        text(v.hint, !fresh ? ' Warte auf einen frischen Kurs nach dem Einstieg.' : arena.running ? ' Regel bleibt an; nächstes neues Signal kann erneut einsteigen.' : ' Neue Einstiege sind pausiert.');
      } else text(v.detail, '');
    }
    applyFilter();
    $('forward-empty').hidden = arena.startedAt !== null;
    if (journalSequence !== arena.sequence) {
      const list = $('forward-journal'); list.replaceChildren();
      for (const event of arena.events) {
        const li = document.createElement('li'); li.dataset.eventType = event.type;
        li.textContent = stamp(event.time) + ' · ' + (event.symbol ? event.symbol.replace('USDT', '') + ' · ' : '') +
          (event.strategy ? STRATEGIES[event.strategy] + ' · ' : '') + event.message;
        list.append(li);
      }
      journalSequence = arena.sequence;
    }
  }
  return {restore, render, onQuote, onBars, pause, stop};
}
