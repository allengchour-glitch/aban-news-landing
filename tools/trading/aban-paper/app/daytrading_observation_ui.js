// Öffentliche Marktbeobachtung; ausschließlich lesende Anfragen, keine Handelssteuerung.
const $ = id => document.getElementById(id);
const panel = $('market-observation');
const ranges = new Set(['1d', '5d', '1mo', '3mo', '1y']);
const number = value => typeof value === 'number' && Number.isFinite(value);
const positive = value => number(value) && value > 0;
const timestamp = value => positive(value) && value <= Date.now() && Number.isFinite(new Date(value).getTime());
const text = value => typeof value === 'string' && value.length <= 500;
const fmt = value => number(value) ? new Intl.NumberFormat('de-DE', {maximumFractionDigits: Math.abs(value) < 1 ? 8 : Math.abs(value) < 10 ? 4 : 2}).format(value) : '—';
const pct = value => number(value) ? `${value > 0 ? '+' : ''}${new Intl.NumberFormat('de-DE', {minimumFractionDigits: 2, maximumFractionDigits: 2}).format(value)} %` : '—';
const when = value => timestamp(value) ? new Date(value).toLocaleString('de-DE', {day:'2-digit', month:'2-digit', year:'numeric', hour:'2-digit', minute:'2-digit'}) : 'Zeit unbekannt';
const ns = 'http://www.w3.org/2000/svg';
let state = null, timer = null, controller = null, sequence = 0, loadingPolls = 0, points = [], chart = null;

function valid(data, symbol, range) {
  if (!data || data.format !== 'aban-market-observation' || data.version !== 1 || data.paperOnly !== true || data.ordersEnabled !== false || data.symbol !== symbol || data.range !== range || !ranges.has(range)) return false;
  if (!['loading','ok','error','disabled'].includes(data.status) || !timestamp(data.servedAt) || !Array.isArray(data.points) || data.points.length > 1100) return false;
  const i = data.instrument;
  if (!i || !['name','category','source','sourceSymbol','referenceNote','currency','unit'].every(k => text(i[k]))) return false;
  if (!['Binance Spot','Yahoo Finance'].includes(i.source) || !['USD','USDT'].includes(i.currency)) return false;
  if (data.fetchedAt !== null && !timestamp(data.fetchedAt)) return false;
  if (!number(data.nextTry) || data.nextTry < 0) return false;
  let last = 0;
  for (const p of data.points) {
    if (!p || !timestamp(p.time) || !positive(p.close) || p.time <= last) return false;
    last = p.time;
  }
  if (data.points.length >= 2 && !statistics(data.points)) return false;
  const q = data.quote;
  if (q !== null && (!q || !positive(q.price) || !timestamp(q.asOf) || ![q.change,q.changePct].every(v => v === null || number(v)) || !text(q.changeLabel) || !['unknown','regular','closed'].includes(q.marketState) || !(q.delaySeconds === null || (number(q.delaySeconds) && q.delaySeconds >= 0)))) return false;
  if (data.status === 'ok' && (!q || !timestamp(data.fetchedAt))) return false;
  return true;
}

function statistics(values) {
  if (values.length < 2) return null;
  const first = values[0].close, last = values.at(-1).close;
  let high = first, low = first, peak = first, drawdown = 0;
  for (const p of values) {
    if (!number((p.close / first - 1) * 100)) return null;
    high = Math.max(high, p.close); low = Math.min(low, p.close); peak = Math.max(peak, p.close);
    drawdown = Math.min(drawdown, (p.close / peak - 1) * 100);
  }
  const change=(last / first - 1) * 100;
  if (![first,last,high,low,drawdown,change,high+Math.max((high-low)*0.14,first*0.0005),100*last/first].every(number)) return null;
  return {first, last, high, low, drawdown, change};
}

function status() {
  const node = $('obs-status');
  if (!state) return;
  const q = state.quote, source = state.instrument.source;
  const age = q && timestamp(q.asOf) ? Math.max(0, Date.now() - q.asOf) : null;
  const stamp = q ? `Kurszeit ${when(q.asOf)}` : 'Noch kein bestätigter Kurs';
  $('obs-quote-time').textContent = `${source} · ${stamp}`;
  if (state.status === 'disabled') {
    node.dataset.state = 'unknown'; node.textContent = 'Externe Marktbeobachtung ist in diesem Programmstart deaktiviert.';
  } else if (state.status === 'error') {
    node.dataset.state = 'warning';
    const delay = Math.max(0, Math.ceil((state.nextTry - Date.now()) / 1000));
    node.textContent = `Kursabruf nicht bestätigt.${q ? ' Angezeigt wird der letzte bekannte Stand.' : ''}${delay ? ` Nächster Versuch frühestens in ${delay} s.` : ' Erneut abfragen möglich.'}`;
  } else if (state.status === 'loading') {
    node.dataset.state = 'loading'; node.textContent = q ? 'Neue Daten werden geladen · bisheriger Kursstand bleibt gekennzeichnet.' : 'Kurs und Verlauf werden vom Anbieter geladen …';
  } else if (source === 'Yahoo Finance') {
    node.dataset.state = 'reference';
    node.textContent = `Öffentliche Referenz · ${state.quote?.delaySeconds != null ? `Anbieter meldet ${fmt(state.quote.delaySeconds / 60)} Minuten Verzögerung` : 'Verzögerung unbekannt; Echtzeit nicht bestätigt'}.${state.quote?.marketState === 'closed' ? ' Börsensitzung geschlossen.' : ''}`;
  } else if (age !== null && age <= 90000 && timestamp(state.fetchedAt) && Date.now() - state.fetchedAt <= 90000) {
    node.dataset.state = 'current'; node.textContent = 'Aktueller öffentlicher Spotkurs · automatische Abfrage, keine Tick-für-Tick-Übertragung.';
  } else {
    node.dataset.state = 'warning'; node.textContent = 'Älterer Kursstand · keine aktuelle Kursbestätigung. Zeitstempel beachten.';
  }
  $('obs-refresh-info').textContent = `${source} · ${!$('obs-auto').checked ? 'Automatik aus' : source === 'Binance Spot' ? 'alle 30 Sekunden' : 'alle 2 Minuten'}${state.fetchedAt ? ` · zuletzt abgerufen ${when(state.fetchedAt)}` : ''}`;
}

function element(tag, attributes = {}, content) {
  const node = document.createElementNS(ns, tag);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, String(value));
  if (content !== undefined) node.textContent = content;
  return node;
}

function selectPoint(index) {
  if (!points.length) return;
  index = Math.max(0, Math.min(points.length - 1, Number(index) || 0));
  $('obs-point').value = String(index);
  const p = points[index], change = (p.close / points[0].close - 1) * 100;
  $('obs-selected').textContent = `${when(p.time)} · ${fmt(p.close)} ${state.instrument.unit} · ${pct(change)} seit erstem Datenpunkt`;
  if (chart) {
    const x = chart.x(p.time), y = chart.y(p.close);
    chart.cursor.setAttribute('x1', x); chart.cursor.setAttribute('x2', x);
    chart.dot.setAttribute('cx', x); chart.dot.setAttribute('cy', y);
  }
}

function draw() {
  const holder = $('obs-chart'), stats = statistics(points);
  chart = null; holder.replaceChildren();
  $('obs-point').disabled = !stats;
  $('obs-point').max = String(Math.max(0, points.length - 1));
  if (!stats) {
    const empty = document.createElement('p'); empty.className = 'obs-empty'; empty.textContent = 'Noch keine ausreichende Kursreihe. Es wird kein Verlauf erfunden.';
    holder.append(empty); $('obs-selected').textContent = 'Mindestens zwei bestätigte Datenpunkte nötig.'; return;
  }
  const width = Math.max(280, Math.min(1100, holder.clientWidth || 1000)), height = width < 500 ? 235 : 310;
  const left = width < 500 ? 8 : 20, right = width < 500 ? 78 : 115, top = 24, bottom = 42;
  const plotWidth = width - left - right, plotHeight = height - top - bottom;
  const percent = $('obs-scale').value === 'percent';
  const convert = value => percent ? (value / stats.first - 1) * 100 : value;
  const min = convert(stats.low), max = convert(stats.high), padding = Math.max((max - min) * 0.14, percent ? 0.05 : stats.first * 0.0005);
  const lower = min - padding, upper = max + padding;
  if (![lower,upper,upper-lower].every(number) || upper<=lower) {const empty=document.createElement('p');empty.className='obs-empty';empty.textContent='Diagrammwerte nicht darstellbar.';holder.append(empty);$('obs-point').disabled=true;return;}
  const x = time => left + (time - points[0].time) / (points.at(-1).time - points[0].time) * plotWidth;
  const y = close => top + (upper - convert(close)) / (upper - lower) * plotHeight;
  const color = stats.change > 0 ? '#59dfb0' : stats.change < 0 ? '#ff8b9c' : '#a0bfff';
  const svg = element('svg', {viewBox:`0 0 ${width} ${height}`, role:'img', 'aria-label':`${state.instrument.name}: ${pct(stats.change)} zwischen ${when(points[0].time)} und ${when(points.at(-1).time)}`});
  svg.append(element('title', {}, `${state.instrument.name} · ${points.length} bestätigte Schlusswerte`));
  for (let i = 0; i < 4; i++) {
    const yy = top + i / 3 * plotHeight, value = upper - i / 3 * (upper - lower);
    svg.append(element('line', {x1:left,x2:width-right,y1:yy,y2:yy,stroke:'#7d96b02b','stroke-dasharray':'3 7'}));
    svg.append(element('text', {x:width-right+12,y:yy+4,fill:'#aebed0','font-size':12}, percent ? `${new Intl.NumberFormat('de-DE',{maximumFractionDigits:2}).format(value)} %` : fmt(value)));
  }
  const path = points.map((p,i) => `${i ? 'L' : 'M'}${x(p.time).toFixed(2)},${y(p.close).toFixed(2)}`).join(' ');
  svg.append(element('path', {d:`${path} L${x(points.at(-1).time)},${top+plotHeight} L${left},${top+plotHeight} Z`,fill:color,opacity:0.055}));
  svg.append(element('path', {d:path,fill:'none',stroke:color,'stroke-width':2.3,'stroke-linecap':'round','stroke-linejoin':'round','vector-effect':'non-scaling-stroke'}));
  const labels=width<500?[0,points.length-1]:[0,Math.floor((points.length-1)/2),points.length-1];
  labels.forEach((index,i) => {
    const p = points[index], label = new Date(p.time).toLocaleString('de-DE', state.range === '1d' ? {hour:'2-digit',minute:'2-digit'} : {day:'2-digit',month:'2-digit',year:state.range==='1y'?'2-digit':undefined});
    svg.append(element('text',{x:x(p.time),y:height-12,fill:'#aebed0','font-size':12,'text-anchor':i===0?'start':i===labels.length-1?'end':'middle'},label));
  });
  const cursor = element('line',{x1:0,x2:0,y1:top,y2:top+plotHeight,stroke:color,opacity:0.5,'stroke-dasharray':'3 4'});
  const dot = element('circle',{cx:0,cy:0,r:4,fill:color,stroke:'#101925','stroke-width':2});
  svg.append(cursor,dot);
  svg.addEventListener('pointermove', event => {
    const rect = svg.getBoundingClientRect(), target = ((event.clientX-rect.left)/rect.width*width-left)/plotWidth;
    const time = points[0].time + Math.max(0,Math.min(1,target)) * (points.at(-1).time-points[0].time);
    let best = 0;
    for (let i=1;i<points.length;i++) if (Math.abs(points[i].time-time)<Math.abs(points[best].time-time)) best=i;
    selectPoint(best);
  });
  holder.append(svg); chart={x,y,cursor,dot}; selectPoint(points.length-1);
}

function clear(message) {
  state = null; points=[]; chart=null;
  for (const id of ['obs-price','obs-period-change','obs-high','obs-low','obs-drawdown','obs-value']) $(id).textContent='—';
  $('obs-unit').textContent=''; $('obs-direction').dataset.direction='unknown'; $('obs-direction-text').textContent='Unbekannt';
  $('obs-quote-change').textContent='Tagesveränderung noch unbekannt'; $('obs-quote-time').textContent='Noch kein bestätigter Kurs';
  $('obs-status').textContent=message; $('obs-status').dataset.state='unknown'; $('obs-reference').textContent='';
  $('obs-coverage').textContent='Zeitraum und Datenumfang nicht bestätigt.'; $('obs-value-note').textContent='Basis 100 · reine Kursänderung'; draw();
}

function render(data) {
  state=data; points=data.points;
  const q=data.quote, i=data.instrument, s=statistics(points);
  $('obs-name').textContent=`${i.name} · ${i.sourceSymbol}`;
  $('obs-price').textContent=q ? fmt(q.price) : '—'; $('obs-unit').textContent=i.unit;
  $('obs-quote-change').textContent=q && number(q.changePct) ? `${pct(q.changePct)} · ${q.changeLabel}` : 'Tagesveränderung nicht bestätigt';
  $('obs-quote-change').dataset.direction=q && number(q.changePct) ? q.changePct>0?'up':q.changePct<0?'down':'flat':'unknown';
  $('obs-reference').textContent=[i.referenceNote, i.source==='Yahoo Finance'?'Öffentliche Referenzquelle; kein freigeschalteter Brokerkurs.':''].filter(Boolean).join(' ');
  const direction=!s?'unknown':s.change>0?'up':s.change<0?'down':'flat';
  $('obs-direction').dataset.direction=direction;
  $('obs-direction-text').textContent={unknown:'Noch offen',up:'Gestiegen',down:'Gefallen',flat:'Unverändert'}[direction];
  $('obs-period-change').textContent=s?pct(s.change):'—';
  $('obs-high').textContent=s?`${fmt(s.high)} ${i.unit}`:'—'; $('obs-low').textContent=s?`${fmt(s.low)} ${i.unit}`:'—';
  $('obs-drawdown').textContent=s?pct(s.drawdown):'—';
  $('obs-value').textContent=s?`100 → ${fmt(100*s.last/s.first)}`:'—';
  $('obs-value-note').textContent=i.unit==='Punkte'?'Wertindex, Start = 100 · kein Geldbetrag':`Wertindex, Start = 100 · ohne Kosten / Ausschüttungen`;
  const sample={ '5m':'5-Minuten-Punkte','1h':'Stundenpunkte','1d':'Tagespunkte'}[data.interval] || 'Datenpunkte';
  $('obs-coverage').textContent=s?`${points.length} ${sample} · tatsächlich geliefert: ${when(points[0].time)} bis ${when(points.at(-1).time)}. Veränderung von ${fmt(s.first)} auf ${fmt(s.last)} ${i.unit}. Letzter Punkt kann noch laufen; Lücken werden nicht ergänzt.`:'Noch zu wenige bestätigte Datenpunkte für die Statistik.';
  status(); draw();
}

function schedule(delay) {
  clearTimeout(timer);
  if (!$('obs-auto').checked || document.hidden) return;
  timer=setTimeout(()=>load(),Math.min(2147483647,Math.max(2000,delay)));
}

async function load(reset=false) {
  clearTimeout(timer); controller?.abort();
  const serial=++sequence, symbol=$('obs-instrument').value, range=$('obs-range').value;
  if (reset) {loadingPolls=0;clear('Neue Auswahl wird geladen …');}
  $('obs-name').textContent=$('obs-instrument').selectedOptions[0]?.textContent || symbol;
  $('obs-refresh').disabled=true;
  const ownController=new AbortController(); controller=ownController; const timeout=setTimeout(()=>ownController.abort(),10000);
  let delay=30000;
  try {
    const response=await fetch(`/api/markets/observation?${new URLSearchParams({symbol,range})}`,{cache:'no-store',signal:ownController.signal});
    if (!response.ok) throw Error('unavailable');
    const data=await response.json();
    if (serial!==sequence) return;
    if (!valid(data,symbol,range)) throw Error('unconfirmed');
    render(data);
    if (data.status==='loading') {loadingPolls++;delay=loadingPolls<=5?2000:15000;}
    else {loadingPolls=0;delay=data.instrument.source==='Binance Spot'?30000:120000;}
    if (data.status==='error') delay=Math.max(30000,data.nextTry-Date.now());
    if (data.status==='disabled') delay=120000;
  } catch {
    if (serial!==sequence) return;
    clear('Marktdaten nicht bestätigt. Verbindung und Quelle prüfen; es werden keine Ersatzkurse angezeigt.');
  } finally {
    clearTimeout(timeout);
    if (serial===sequence) {$('obs-refresh').disabled=false;schedule(delay);}
  }
}

async function catalog() {
  try {
    const response=await fetch('/api/markets/catalog',{cache:'no-store',signal:AbortSignal.timeout(10000)});
    if (!response.ok) return;
    const data=await response.json();
    if (data.format!=='aban-market-catalog' || !Array.isArray(data.items) || data.items.length>100) return;
    const selection=$('obs-instrument').value;
    const options=data.items.filter(i=>i && /^[A-Z0-9]{2,16}$/.test(i.symbol) && text(i.name)).map(i=>{
      const option=document.createElement('option');option.value=i.symbol;option.textContent=`${i.name} · ${i.symbol}`;return option;
    });
    if (!options.length) return;
    $('obs-instrument').replaceChildren(...options);
    if (options.some(o=>o.value===selection)) $('obs-instrument').value=selection;
  } catch { /* BTC bleibt als bekannte Auswahl verfügbar. */ }
}

if (panel) {
  $('obs-refresh').addEventListener('click',()=>load());
  $('obs-instrument').addEventListener('change',()=>load(true));
  $('obs-range').addEventListener('change',()=>load(true));
  $('obs-scale').addEventListener('change',draw);
  $('obs-point').addEventListener('input',event=>selectPoint(event.target.value));
  $('obs-auto').addEventListener('change',()=>{clearTimeout(timer);status();if($('obs-auto').checked) load();});
  document.addEventListener('visibilitychange',()=>{clearTimeout(timer);if(!document.hidden&&$('obs-auto').checked) load();});
  window.addEventListener('aban-observe-market',event=>{
    const symbol=event.detail?.symbol;
    if ([...$('obs-instrument').options].some(o=>o.value===symbol)) {
      $('obs-instrument').value=symbol;load(true);panel.scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth',block:'start'});
    }
  });
  let chartWidth=0;
  new ResizeObserver(entries=>{const width=Math.round(entries[0].contentRect.width);if(width!==chartWidth){chartWidth=width;if(state)draw();}}).observe($('obs-chart'));
  setInterval(()=>{if(!document.hidden) status();},10000);
  catalog().finally(()=>load());
}
