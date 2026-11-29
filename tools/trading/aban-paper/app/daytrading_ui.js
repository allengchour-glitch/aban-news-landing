import './daytrading_catalog_ui.js';
import {scalpingPanel} from './daytrading_scalping_ui.js';
import {qualityPanel} from './daytrading_quality_ui.js';
import {contextPanel} from './daytrading_context_ui.js';
import {marketModel, renderMarketChart, chartRange, chartTime, ChartHistory, highlightChange} from './daytrading_charts.js';
import {forwardPanel} from './daytrading_forward_ui.js';
import {start, open, close, protect, pnl, signal, plan, entryGate, POLICY, STRATEGIES} from './daytrading_kern.js';
import {compareMarkets} from './daytrading_vergleich.js';
import {liveQuote as quote, retryDeadline} from './daytrading_live.js';
import {validateAccount, persistAccount} from './daytrading_state.js';
const $ = id => document.getElementById(id), symbols = ['BTCUSDT', 'ETHUSDT'];
const money = n => n.toLocaleString('de-DE', {minimumFractionDigits: 2, maximumFractionDigits: 2});
const KEY = 'aban-daytrading-papier-v1';
let state = start(), auto = false, seen = null, busy = false, blocked = false, storageOK = true, hasLock = false;
let nextTry = 0;
const prices = {}, bars = {}, nextCandles = {}, barsReceivedAt = {};
const scalping = scalpingPanel({market:symbol=>({quote:prices[symbol],rows:bars[symbol]})});
const quality = qualityPanel({markets: () => Object.fromEntries(symbols.map(s => [s, (bars[s] || []).filter(r => Number(r[6]) < Date.now())])),
  ready: () => symbols.every(s => fresh(s) && (bars[s] || []).filter(r => Number(r[6]) < Date.now()).length >= 48)});
const surroundings = contextPanel({canWrite: () => hasLock, market: symbol => ({quote:prices[symbol],rows:bars[symbol]})});
const forward = forwardPanel({environment: () => surroundings.snapshot(),canWrite: () => hasLock,
  market: symbol => ({quote: prices[symbol], rows: bars[symbol]}),
  entryAvailable: () => storageOK && !state.halted && navigator.onLine && Date.now() >= nextTry && !document.hidden,
  entryBlockReason: () => !storageOK ? 'Lokaler Speicher fehlerhaft.' : state.halted ? 'Alles gestoppt; manuelles Papierkonto erst wieder freigeben.' :
    !navigator.onLine ? 'Offline.' : Date.now() < nextTry ? 'Binance-Wartefrist aktiv.' : document.hidden ? 'Fenster im Hintergrund.' : ''});
function restoreState() {
try {
  const raw = localStorage.getItem(KEY);
  if (raw) {
    state = validateAccount(JSON.parse(raw));
  }
  blocked = !!state.halted;
  nextTry = Math.max(nextTry, state.marketPauseUntil || 0);
  if (state.position) $('symbol').value = state.position.symbol;
} catch { storageOK = false; $('message').textContent = 'Lokaler Speicher unlesbar. Handel gesperrt; bitte Browserdaten dieses Papierkontos prüfen.'; }
}
restoreState();
function save() {
  if (!hasLock) throw Error('Dieses Fenster besitzt die Kontosperre nicht.');
  try { persistAccount(localStorage, KEY, state); }
  catch { storageOK = false; auto = false; throw Error('Speichern fehlgeschlagen. Änderung/Stopp nicht dauerhaft gespeichert. Handel gesperrt; diese Seite offen lassen.'); }
}
function fresh(symbol) { try { if (!navigator.onLine) return false; quote(prices[symbol]); return true; } catch { return false; } }
function selected() { return $('symbol').value; }
function message(text) { $('message').textContent = text; }
function strategyReady() { try { return !!signal(bars[selected()] || [], Date.now(), $('strategy').value).candle; } catch { return false; } }
function closePosition(reason) {
  if (!state.position) return;
  if (!fresh(state.position.symbol)) throw Error('Kein frischer Kurs zum Schließen.');
  state = close(state, prices[state.position.symbol], reason);
  state.closeRequested = false;
  save();
}
function watchPosition() {
  if (!hasLock || !storageOK || !state.position || !fresh(state.position.symbol)) return;
  if (state.closeRequested) {
    closePosition('Stopp-Knopf');
    message('Angeforderte Papier-Schließung ausgeführt. Neue Einstiege bleiben gesperrt.');
    return;
  }
  const next = protect(state, prices[state.position.symbol]);
  if (next !== state) { const closed = !next.position; state = next; save(); if (closed) message('Papierposition geschlossen: ' + state.trades[0].reason + '.'); }
}
let comparisonRevision = 0;
function showComparison(report) {
  $('comparison-info').textContent = new Date(report.from).toLocaleString('de-DE', {timeZone:'Europe/Zurich'}) + ' bis ' + new Date(report.to).toLocaleString('de-DE', {timeZone:'Europe/Zurich'}) +
    ' · ' + report.rowsPerMarket + ' Minuten je Markt · 100 Papier-USDT je Trade, Stop 1 %, Ziel 2 %, maximal 15 Minuten. Gebühren 0,05 % plus halber Spread 0,01 % und Schlupf 0,01 % je Richtung (Annahmen).';
  $('comparison-results').replaceChildren();
  for (const r of report.results) {
    const tr = document.createElement('tr');
    for (const [i, value] of [r.symbol, r.name, r.count, money(r.net), money(r.fees), r.winRate == null ? '—' : (r.winRate * 100).toFixed(1).replace('.', ',') + ' %', (r.drawdownAtCloses * 100).toFixed(2).replace('.', ',') + ' %'].entries()) {
      const td = document.createElement('td'); td.textContent = value; td.className = i >= 2 ? 'number' : '';
      if (i === 3) td.classList.add(r.net > 0 ? 'gain' : r.net < 0 ? 'loss' : 'mut'); tr.append(td);
    }
    $('comparison-results').append(tr);
  }
}
$('compare').onclick = () => {
  try {
    if (!symbols.every(s => fresh(s) && bars[s])) throw Error('Erst auf aktuelle Kurse beider Märkte warten.');
    const now = Date.now(), markets = Object.fromEntries(symbols.map(s => [s, bars[s].filter(r => Number(r[6]) < now)]));
    const report = compareMarkets(markets, now);
    comparisonRevision++;
    showComparison(report);
    $('comparison-status').textContent = 'Vergleich neu gerechnet · vergangene Minuten, keine neuen Positionen im Papierkonto.';
  } catch (e) { $('comparison-status').textContent = e.message; }
};
fetch('/strategie-vergleich.json', {cache: 'no-store'}).then(r => {
  if (!r.ok) throw Error(); return r.json();
}).then(report => {if (comparisonRevision === 0) showComparison(report);}).catch(() => { if (comparisonRevision === 0) $('comparison-status').textContent = 'Kein gespeicherter Vergleich vorhanden. Mit aktuellen Kursen kann die letzte Stunde verglichen werden.'; });
function render() {
  scalping.render();
  forward.render();
  quality.render();
  surroundings.render();
  const links = [...document.querySelectorAll('nav a[href^="#"]')];
  const active = links.filter(a => document.querySelector(a.getAttribute('href')).getBoundingClientRect().top <= 140).at(-1) || links[0];
  for (const link of links) {if (link === active) link.setAttribute('aria-current', 'location'); else link.removeAttribute('aria-current');}
  $('market-clock').textContent = new Date().toLocaleTimeString('de-DE', {timeZone:'Europe/Zurich'}) + ' · Zürich';
  $('compare').disabled = !symbols.every(s => fresh(s) && bars[s]);
  if (auto && (Date.now() < nextTry || !fresh(selected()) || !strategyReady() || document.hidden)) {
    auto = false; $('auto-status').textContent = 'Auto ist AUS: Kurs-/Signaldaten fehlen oder Seite im Hintergrund. Nach Erholung bewusst neu starten.';
  }
  const gate = entryGate(state);
  if (gate && auto) { auto = false; $('auto-status').textContent = 'Auto ist AUS · ' + gate; }
  $('risk-status').textContent = !storageOK ? 'Speicherfehler: Kontostand oder Änderung nicht dauerhaft gesichert. Neue Aktionen gesperrt.' : state.halted ? (state.closeRequested ? 'Gestoppt · Schließung vorgemerkt. Warte auf frischen Positionskurs.' : 'Papierkonto gestoppt. Erst bewusst wieder freigeben.') :
    gate || 'Einstiege freigegeben · Stop-Risiko maximal 0,5 % · Tagesverlustbudget 2 % · nach 2 Verlusten 10 Minuten Pause.';
  $('resume').hidden = !state.halted;
  $('resume').disabled = !hasLock || !storageOK || !!state.position || !!state.closeRequested;
  symbols.forEach(s=>{displayHistory.refresh(s);if(chartRange($('chart-window').value).interval!=='1m')paintMarket(s);});
  const states = symbols.map(s => {
    const q = prices[s], good = fresh(s);
    $(s + '-card').dataset.live = String(good);
    const now=Date.now(), live = good && navigator.onLine && now>=nextTry && now>=q.bookRequestedAt;
    if(!live){
      for(const suffix of ['-price','-account-price','-chart'])highlightChange($(s+suffix),null,{enabled:false});
    }
    $(s+'-account-market').dataset.live=String(live);
    $(s+'-account-price').textContent=live ? money(q.bid+(q.ask-q.bid)/2)+' USDT' : '—';
    $(s+'-account-book').textContent=live ? 'Bid '+money(q.bid)+' · Ask '+money(q.ask) : 'Kein aktuell bestätigter Buchkurs';
    const age=q && now>=q.bookRequestedAt ? Math.floor((now-q.bookRequestedAt)/1000) : null;
    $(s+'-account-age').textContent=live ? 'Live · '+age+' s' : !navigator.onLine ? 'Offline' : Date.now()<nextTry ? 'Binance-Wartefrist' : q ? 'Kurs veraltet' : 'Warte auf Live-Kurs';

    if (q) { $(s + '-time').textContent = (good ? 'Live · ' : 'Veraltet · ') + new Date(q.time).toLocaleTimeString('de-DE', {timeZone:'Europe/Zurich'}); $(s + '-time').className = good ? 'gain' : 'loss'; }
    return s.replace('USDT', '') + ': ' + (good ? 'Kurs aktuell' : 'kein frischer Kurs');
  });
  $('connection-status').textContent = !navigator.onLine ? 'Offline · keine neuen Einstiege; Auto ist aus.' :
    Date.now() < nextTry ? 'Binance-Wartefrist bis ' + new Date(nextTry).toLocaleTimeString('de-DE', {timeZone:'Europe/Zurich'}) + ' · neue Abfragen pausiert.' : states.join(' · ');
  $('connection-status').dataset.state = navigator.onLine && Date.now() >= nextTry && symbols.every(fresh) ? 'live' : 'paused';
  $('overview-feed').textContent=$('connection-status').textContent;
  $('overview-feed').dataset.state=$('connection-status').dataset.state;
  const p = state.position, q = p && prices[p.symbol];
  let gain = 0, valued = !p;
  if (p && q) {
    try {gain = pnl(state, q); valued = Number.isFinite(state.cash + gain);} catch {valued = false;}
  }
  const equity = valued ? state.cash + gain : null;
  $('equity').textContent = !valued ? 'Warte auf gültigen Kurs …' : money(equity) + (p && !fresh(p.symbol) ? ' (alt)' : '');
  $('net').textContent = !valued ? '—' : money(equity - 10000) + (p && !fresh(p.symbol) ? ' (alt)' : '');
  $('net').className = !valued ? 'mut' : equity >= 10000 ? 'gain' : 'loss';
  $('count').textContent = state.trades.length;
  $('wins').textContent = state.trades.length ? Math.round(100 * state.trades.filter(t => t.net > 0).length / state.trades.length) + ' %' : '—';
  $('position').replaceChildren();
  for (const text of p ? [p.symbol + ' · ' + p.side.toUpperCase(), 'Strategie: ' + (STRATEGIES[p.strategy] || 'Manuell'), 'Einstieg: ' + money(p.entry),
    'Stop: ' + money(p.stop) + ' · Ziel: ' + money(p.target),
    p.maxMinutes ? 'Zeitlimit: ' + new Date(p.time + p.maxMinutes * 60000).toLocaleTimeString('de-DE', {timeZone:'Europe/Zurich'}) : 'Kein Zeitlimit.',
    p.trailingActivation ? 'Nachgezogener Stop: ' + (p.trailingActive ? 'aktiv' : 'wartet auf +' + p.trailingActivation + ' % Kursgewinn') : 'Nachgezogener Stop: aus.',
    valued ? 'Offenes Ergebnis nach Ausstiegsgebühr: ' + money(gain) + ' USDT' + (fresh(p.symbol) ? '' : ' (alter Kurs)') : 'Warte auf bewertbaren Positionskurs …'] : ['Keine offene Position.']) {
    const row = document.createElement('p'); row.textContent = text; $('position').append(row);
  }
  for (const id of ['long', 'short']) $(id).disabled = !hasLock || blocked || !storageOK || Date.now() < nextTry || !!gate || !!p || auto || !fresh(selected());
  $('close').disabled = !hasLock || !p || !storageOK || !fresh(p.symbol);
  $('symbol').disabled = !!p || auto;
  for (const id of ['amount', 'stop', 'target', 'maxMinutes', 'trailingActivation', 'trailingGap', 'strategy']) $(id).disabled = !!p || auto;
  $('auto').disabled = !auto && (!hasLock || blocked || !storageOK || Date.now() < nextTry || !!gate || !!p || !fresh(selected()) || !strategyReady());
  $('auto').textContent = auto ? 'Auto-Simulation ausschalten' : 'Auto-Simulation starten';
  $('auto').setAttribute('aria-pressed', String(auto));
  try {
    if (!fresh(selected())) throw Error('Kein aktueller Kurs für die Kosten-Vorschau.');
    const plans = ['long', 'short'].map(side => {
      const x = plan(side, Number($('amount').value), Number($('stop').value), Number($('target').value), prices[selected()]);
      return side.toUpperCase() + ': Verlust am Stop ' + money(x.stopLoss) + ', Ziel netto +' + money(x.targetNet) + ', sofortiger Hin-/Rückweg ' + money(x.immediateCost) + ' USDT.';
    });
    $('costs').textContent = plans.join(' ') + ' Risiko-Obergrenze: ' + money(state.cash * POLICY.tradeRisk) + ' USDT. Ohne Kurslücke oder zusätzlichen Schlupf.';
  } catch { $('costs').textContent = 'Kosten-Vorschau benötigt gültige Eingaben und aktuelle Kurse.'; }
  $('history').replaceChildren();
  for (const t of state.trades) {
    const tr = document.createElement('tr');
    for (const [i,val] of [t.symbol, t.side.toUpperCase(), STRATEGIES[t.strategy] || 'Manuell / älterer Trade', money(t.entry), money(t.exit), money(t.net), t.fees == null ? '—' : money(t.fees), t.reason].entries()) {
      const td = document.createElement('td'); td.textContent = val; td.className = i >= 3 && i <= 6 ? 'number' : '';
      if (i === 5) td.classList.add(t.net > 0 ? 'gain' : t.net < 0 ? 'loss' : 'mut'); tr.append(td);
    }
    $('history').append(tr);
  }
  if (!state.trades.length) { const tr = $('history').insertRow(); const td = tr.insertCell(); td.colSpan = 8; td.textContent = 'Noch keine Trades.'; }
}
function buy(side) {
  if (!storageOK || blocked || state.halted || Date.now() < nextTry || !fresh(selected())) throw Error('Handel ist gesperrt oder Kurs nicht frisch.');
  state = open(state, side, Number($('amount').value), Number($('stop').value), Number($('target').value), prices[selected()], Date.now(), {
    maxMinutes: Number($('maxMinutes').value), trailingActivation: Number($('trailingActivation').value), trailingGap: Number($('trailingGap').value)});
  state.position.environment = surroundings.snapshot();
  state.position.symbol = selected(); state.position.strategy = auto ? $('strategy').value : 'manuell'; save();
  message(side.toUpperCase() + ' im Papierkonto eröffnet.');
}
function run(fn) { try { if (!hasLock || !storageOK) throw Error('Papierkonto ist gesperrt.'); fn(); } catch (e) { auto = false; message(e.message); } render(); }
for (const side of ['long', 'short']) $(side).onclick = () => run(() => buy(side));
$('close').onclick = () => run(() => { if (state.position) { closePosition('Manuell'); message('Papierposition geschlossen.'); } });
$('auto').onclick = () => run(() => {
  if (auto) { auto = false; $('auto-status').textContent = 'Auto ist AUS. Eine offene Position bleibt mit Stop und Ziel bestehen.'; return; }
  if (blocked || !storageOK || state.position) throw Error('Auto kann gerade nicht starten.');
  quote(prices[selected()]);
  seen = signal(bars[selected()] || [], Date.now(), $('strategy').value).candle;
  if (!seen) throw Error('Noch keine vollständigen Minutenkerzen.');
  auto = true; $('auto-status').textContent = 'Auto ist AN · wartet auf die nächste neue Signalkerze.';
});
$('halt').onclick = () => run(() => {
  auto = false; blocked = true; state.halted = true; state.closeRequested = !!state.position;
  // Getrennte Testbücher auch dann stoppen, wenn das manuelle Konto nicht mehr gespeichert werden kann.
  forward.stop();
  save(); // Den manuellen Schließwunsch vor seiner Ausführung sichern.
  $('auto-status').textContent = 'Gestoppt. Die Sperre bleibt beim Neuladen bestehen.';
  watchPosition();
  message(state.closeRequested ? 'Stopp gespeichert. Papierposition noch offen; Schließung beim nächsten frischen Kurs vorgemerkt.' : 'Stopp gespeichert. Keine offene Papierposition.');
});
$('resume').onclick = () => run(() => {
  if (state.position || state.closeRequested) throw Error('Erst die offene Papierposition schließen lassen.');
  state.halted = false; blocked = false; save();
  $('auto-status').textContent = 'Auto ist AUS. Einstiege wieder freigegeben; Automatik separat starten.';
  message('Papierkonto wieder freigegeben. Verlustsperren bleiben bestehen.');
});
$('symbol').onchange = render;
$('export').onclick = () => {
  const header = 'Markt,Richtung,Strategie,Einstieg,Ausstieg,Netto-USDT,Gebuehren-USDT,Grund\n';
  const rows = state.trades.map(t => [t.symbol, t.side, t.strategy || 'manuell/alt', t.entry, t.exit, t.net, t.fees ?? '', t.reason].map(x => '"' + String(x).replaceAll('"', '""') + '"').join(',')).join('\n');
  const url = URL.createObjectURL(new Blob([header + rows], {type: 'text/csv;charset=utf-8'}));
  const a = document.createElement('a'); a.href = url; a.download = 'papier-trades.csv'; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
};
async function get(path) {
  if (Date.now() < nextTry) throw Error('Binance drosselt die Abfragen. Gespeicherte Wartefrist wird eingehalten.');
  const r = await fetch('https://data-api.binance.vision/api/v3/' + path, {cache: 'no-store', signal: AbortSignal.timeout(7000)});
  if (r.status === 429 || r.status === 418) {
    nextTry = retryDeadline(r.headers.get('Retry-After'), Date.now(), nextTry);
    state.marketPauseUntil = nextTry;
    save();
    throw Error('Binance drosselt die Abfragen. Auto gestoppt; Wartezeit wird eingehalten.');
  }
  if (!r.ok) throw Error('Binance-Marktdaten nicht erreichbar (HTTP ' + r.status + ').');
  return r.json();
}
const displayHistory = new ChartHistory({loader:get,
  allowed:()=>hasLock && storageOK && navigator.onLine && !document.hidden && Date.now()>=nextTry,
  onChange:(symbol,range)=>{if($('chart-window').value===range)paintMarket(symbol);}});
function paintMarket(symbol) {
  try {
    const range=$('chart-window').value,spec=chartRange(range), history=spec.interval==='1m'?null:displayHistory.read(symbol,range);
    if(spec.interval!=='1m' && !history?.rows)throw Error(Date.now()<nextTry?'Binance-Wartefrist · Verlauf wird später geladen.':history?.error||'Verlauf für '+spec.label+' wird geladen …');
    const model = marketModel(history?history.rows:bars[symbol], Date.now(), range);
    const sourceTime=history?.fetchedAt || barsReceivedAt[symbol];
    const sourceFresh=Number.isFinite(sourceTime)&&sourceTime<=Date.now()&&Date.now()-sourceTime<=180000&&
      (!history||history.status==='ok')&&fresh(symbol)&&Date.now()>=nextTry;
    renderMarketChart($(symbol + '-chart'), model, $('chart-style').value, symbol,{fresh:sourceFresh});
    const value = model.change;
    $(symbol + '-change').textContent = value === null ? 'Änderung unbekannt' : (value >= 0 ? '+' : '') + value.toFixed(2).replace('.', ',') + ' % · ' + model.candles.length + ' Kerzen';
    $(symbol + '-change').className = 'market-change ' + (value === null || value === 0 ? 'mut' : value > 0 ? 'gain' : 'loss');
    const older=history && (history.status==='error' || !Number.isFinite(sourceTime) || sourceTime>Date.now() || Date.now()-sourceTime>180000);
    $(symbol + '-chart-caption').textContent = spec.label+' · '+model.candles.length + ' abgeschlossene '+spec.candleLabel+'-Kerzen · letzter Schluss ' + chartTime(model.to,spec,true)+
      (older?' · Verlauf nicht aktuell bestätigt.':history?.status==='loading'?' · Verlauf wird aktualisiert.':'')+
      (history?' · Kurs oben: aktuelles Orderbuch; Grafik: abgeschlossene Kerzen.':'');
  } catch (e) {
    highlightChange($(symbol+'-chart'),null,{enabled:false});
    $(symbol + '-chart-caption').textContent = e.message;
    const empty = document.createElement('div'); empty.className = 'chart-placeholder'; empty.textContent = 'Warte auf gültige Kerzendaten.';
    $(symbol + '-chart').replaceChildren(empty); $(symbol + '-change').textContent = '—'; $(symbol + '-change').className = 'market-change mut';
  }
}
$('chart-style').onchange=()=>symbols.forEach(paintMarket);
$('chart-window').onchange=()=>{
  displayHistory.select($('chart-window').value);
  symbols.forEach(symbol=>{paintMarket(symbol);displayHistory.refresh(symbol);});
};
async function updateMarket(symbol) {
  const bookRequestedAt = Date.now();
  const [b, trades] = await Promise.all([get('ticker/bookTicker?symbol=' + symbol), get('trades?symbol=' + symbol + '&limit=1')]);
  if (!Array.isArray(trades) || !trades.length) throw Error('Keine aktuellen Börsenhandel verfügbar.');
  const q = {bid: Number(b.bidPrice), ask: Number(b.askPrice), time: Number(trades[0].time), bookRequestedAt};
  quote(q);
  if (state.position?.symbol === symbol) {
    try {
      if (!Number.isFinite(state.cash + pnl(state, q))) throw Error('Positionswert numerisch nicht darstellbar.');
    } catch (e) {
      delete prices[symbol];
      $(symbol + '-time').textContent = 'Ungültiger Positionskurs';
      $(symbol + '-time').className = 'loss';
      throw e;
    }
  }
  const previous=prices[symbol];
  prices[symbol] = q;
  const mid = q.bid + (q.ask - q.bid) / 2;
  $(symbol + '-price').textContent = money(mid);
  const oldMid=previous?previous.bid+(previous.ask-previous.bid)/2:null;
  const tone=Number.isFinite(oldMid)?mid>oldMid?'up':mid<oldMid?'down':'neutral':'neutral';
  for(const suffix of ['-price','-account-price'])highlightChange($(symbol+suffix),money(mid),{enabled:fresh(symbol)&&Date.now()>=nextTry,tone});
  $(symbol + '-ask').textContent = money(q.ask);
  $(symbol + '-bid').textContent = money(q.bid);
  $(symbol + '-spread-value').textContent = ((q.ask-q.bid)/mid*100).toLocaleString('de-DE', {minimumFractionDigits:3,maximumFractionDigits:5}) + ' %';
  $(symbol + '-spread').textContent = 'Kauf ' + money(q.ask) + ' · Verkauf ' + money(q.bid);
  // Positionsschutz sofort: nicht auf Kerzen oder den anderen Markt warten.
  watchPosition(); forward.onQuote(symbol, q); render();
  if (Date.now() >= (nextCandles[symbol] || 0)) {
    nextCandles[symbol] = Date.now() + 15000; // Kerzenfehler sperren den Quote-Pfad nicht.
    const rows = await get('klines?symbol=' + symbol + '&interval=1m&limit=60');
    signal(rows);
    bars[symbol] = rows;
    barsReceivedAt[symbol] = Date.now();
    forward.onBars(symbol);
    nextCandles[symbol] = (Math.floor(Date.now() / 60000) + 1) * 60000 + 1500;
    paintMarket(symbol);
  }
}
async function tick() {
  if (!hasLock || busy || Date.now() < nextTry || !navigator.onLine || !storageOK) return;
  busy = true;
  try {
    const results = await Promise.allSettled(symbols.map(updateMarket));
    const failed = results.find(r => r.status === 'rejected');
    if (failed) throw failed.reason;
    if (auto && !document.hidden) {
      const s = signal(bars[selected()], Date.now(), $('strategy').value);
      if (s.candle !== seen && prices[selected()].bookRequestedAt > Math.max(s.candle, barsReceivedAt[selected()] || 0)) {
        seen = s.candle; if (s.side && !state.position) buy(s.side);
      }
      $('auto-status').textContent = 'Auto ist AN · letzte Kerze ' + new Date(seen).toLocaleTimeString('de-DE', {timeZone:'Europe/Zurich'}) + ' · ' + (state.position ? 'Position wird überwacht.' : 'wartet auf ein neues Signal.');
    }
    if ($('message').textContent === 'Live-Kurse werden geladen …') message('Bereit. Markt wählen und Long oder Short im Papierkonto testen.');
  } catch (e) {
    auto = false; forward.pause('Kursabfrage fehlgeschlagen: ' + e.message);
    $('auto-status').textContent = 'Auto ist AUS. Nach Kursausfall bitte bewusst neu starten.'; message(e.message);
  } finally { busy = false; render(); }
}
document.addEventListener('visibilitychange', () => { if (document.hidden && auto) { auto = false; $('auto-status').textContent = 'Auto ist AUS: Seite im Hintergrund. Offene Papierposition bleibt bestehen.'; } render(); });
addEventListener('offline', () => {auto = false; $('auto-status').textContent = 'Auto ist AUS: offline. Nach Erholung bewusst neu starten.'; render();});
addEventListener('online', () => {render(); tick();});
// Ein zweites Fenster würde dieselbe Sitzung gegeneinander überschreiben.
if (navigator.locks) navigator.locks.request(KEY, {ifAvailable: true}, async lock => {
  if (!lock) { blocked = true; message('Dieses Papierkonto ist bereits in einem anderen Fenster geöffnet.'); render(); return; }
  restoreState(); hasLock = true; surroundings.start(); forward.restore(); render(); tick(); setInterval(tick, 5000); setInterval(render, 1000);
  await new Promise(() => {});
});
else { blocked = true; message('Dieser Browser unterstützt die Fenstersperre nicht. Bitte aktuelles Chrome, Edge oder Firefox verwenden.'); render(); }
