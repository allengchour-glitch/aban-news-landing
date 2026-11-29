import {updateSettings,settingsSummary} from './daytrading_settings_ui.js';
import {updatePositions} from './daytrading_positions_ui.js';
import {updateDecisions} from './daytrading_decisions_ui.js';
import {updateTradeOverview} from './daytrading_trades_ui.js';
import {STRATEGIES} from './daytrading_kern.js';
import {serviceFresh,serviceView,marketSymbols} from './daytrading_decisions.js';
const el = id => document.getElementById(id);
const money = value => Number.isFinite(value) ? value.toLocaleString('de-DE', {minimumFractionDigits: 2, maximumFractionDigits: 2}) : '—';
let token = '', busy = false, signature = '', lastId = 0, exporting = false;
let reading = false, epoch = 0, healthData = null, parallelDirty = false;
const controls = ['start', 'pause', 'stop','full-paper','hold-enable','hold-disable','hold-profit-on','hold-profit-off'];
function disable(value) {for (const action of controls) el('service-' + action).disabled = value; el('service-parallel').disabled=value; el('service-parallel-apply').disabled=value;if(!value)updateHold(healthData);}
function updateHold(data,now=Date.now()) {
  const card=el('service-hold');
  if(!card)return;
  const enable=el('service-hold-enable'),close=el('service-hold-disable');
  const profit=el('service-hold-profit'),profitOn=el('service-hold-profit-on'),profitOff=el('service-hold-profit-off');
  const unknown=()=>{
    card.dataset.state='unknown';
    el('service-hold-state').textContent='Nicht bestätigt';
    for(const id of ['entry','mark','net'])el('service-hold-'+id).textContent='—';
    el('service-hold-net').classList.remove('gain','loss');
    el('service-hold-since').textContent='Position nicht bestätigt';
    el('service-hold-freshness').textContent='Kein bestätigter Kurs';
    el('service-hold-detail').textContent='Dienststand nicht bestätigt. Öffnung, Überwachung und Schließung sind nicht bestätigt.';
    el('service-hold-history').textContent='Abschlüsse und Gebühren noch nicht bestätigt.';
    enable.disabled=true;close.disabled=true;profitOn.disabled=true;profitOff.disabled=true;
    profit.dataset.state='unknown';el('service-hold-profit-state').textContent='Einstellung nicht bestätigt';
    el('service-hold-profit-detail').textContent='Gewinnmitnahme und Wiedereröffnung nicht bestätigt. Dienststatus prüfen.';
    el('service-hold-last-exit').hidden=true;
  };
  if(!data||data.available!==true){if(!card.hidden)unknown();return;}
  const hold=data.dauerposition;
  if(hold==null){card.hidden=true;enable.disabled=true;close.disabled=true;profitOn.disabled=true;profitOff.disabled=true;return;}
  card.hidden=false;
  if(typeof hold!=='object'||Array.isArray(hold)||typeof hold.enabled!=='boolean'||typeof hold.hasPosition!=='boolean'||
    !['off','waiting','open','closing'].includes(hold.state)||hold.symbol!=='BTCUSDT'||hold.amount!==100||typeof hold.quoteFresh!=='boolean'||
    ({off:hold.enabled||hold.hasPosition,waiting:!hold.enabled||hold.hasPosition,open:!hold.enabled||!hold.hasPosition,closing:hold.enabled||!hold.hasPosition}[hold.state])){unknown();return;}
  const fresh=serviceView(data,now).fresh;
  if(!fresh){unknown();return;}
  const quoteTime=data.health?.markets?.BTCUSDT?.bookRequestedAt;
  const markFresh=hold.quoteFresh&&Number.isFinite(quoteTime)&&now>=quoteTime&&now-quoteTime<=10000;
  card.dataset.state=hold.state;
  el('service-hold-state').textContent={off:'Ausgeschaltet',waiting:'Öffnung angefordert',open:'Long-Position offen',closing:'Schließung angefordert'}[hold.state];
  el('service-hold-entry').textContent=hold.hasPosition&&Number.isFinite(hold.entryPrice)&&hold.entryPrice>0?money(hold.entryPrice)+' USDT':'—';
  el('service-hold-since').textContent=hold.hasPosition&&Number.isFinite(hold.entryAt)&&hold.entryAt>0&&hold.entryAt<=now?'Seit '+new Date(hold.entryAt).toLocaleString('de-DE',{timeZone:'Europe/Zurich'}):hold.hasPosition?'Einstiegszeit nicht bestätigt':'Noch keine offene Position';
  el('service-hold-mark').textContent=markFresh&&Number.isFinite(hold.markPrice)&&hold.markPrice>0?money(hold.markPrice)+' USDT':'—';
  el('service-hold-freshness').textContent=markFresh?'Frische BTC-Kursmarkierung':'Kurs nicht aktuell bestätigt';
  const net=hold.hasPosition?(markFresh&&Number.isFinite(hold.openNet)?hold.openNet:null):null;
  el('service-hold-net').textContent=money(net);
  el('service-hold-net').classList.toggle('gain',Number.isFinite(net)&&net>0);
  el('service-hold-net').classList.toggle('loss',Number.isFinite(net)&&net<0);
  el('service-hold-detail').textContent={off:'Ausgeschaltet. Bei Aktivierung wird eine eigene BTC-Long-Position mit 100 Papier-USDT angefordert.',waiting:'Aktivierung gespeichert. Wartet auf einen frischen BTC-Kurs; noch keine Position eröffnet.',open:markFresh?'Die BTC-Dauerposition wird gehalten. Ihre Bewertung verändert sich mit dem Kurs.':'Position weiterhin offen. Für die aktuelle Bewertung fehlt ein frischer Kurs.',closing:'Schließung gespeichert. Position bleibt bis zur bestätigten Ausführung bei frischem Kurs offen.'}[hold.state];
  const validHistory=Number.isFinite(hold.closedNet)&&Number.isFinite(hold.fees)&&hold.fees>=0&&Number.isSafeInteger(hold.closedTrades)&&hold.closedTrades>=0;
  el('service-hold-history').textContent=validHistory?'Dauerposition bisher: '+hold.closedTrades+' Abschlüsse · '+money(hold.closedNet)+' Papier-USDT geschlossenes Netto · '+money(hold.fees)+' Papier-USDT gebuchte Gebühren.':'Abschlüsse und Gebühren noch nicht bestätigt.';
  enable.disabled=busy||!token||hold.enabled||hold.hasPosition;
  close.disabled=busy||!token||(!hold.enabled&&!hold.hasPosition)||hold.state==='closing';
  const profitPresent=Object.hasOwn(hold,'takeProfitEnabled')||Object.hasOwn(hold,'takeProfitNet');
  profit.hidden=!profitPresent;
  const profitValid=typeof hold.takeProfitEnabled==='boolean'&&Number.isFinite(hold.takeProfitNet)&&hold.takeProfitNet>0;
  profitOn.disabled=busy||!token||!profitValid||hold.takeProfitEnabled===true||hold.state==='closing';
  profitOff.disabled=busy||!token||!profitValid||hold.takeProfitEnabled!==true||hold.state==='closing';
  profit.dataset.state=!profitValid?'unknown':hold.takeProfitEnabled?'on':'off';
  el('service-hold-profit-state').textContent=!profitValid?'Einstellung nicht bestätigt':hold.takeProfitEnabled?'Aktiv · ab '+money(hold.takeProfitNet)+' Papier-USDT netto':'Aus · Position halten';
  el('service-hold-profit-detail').textContent=!profitValid?'Gewinnschwelle ist nicht bestätigt. Keine automatische Schließung zugesagt.':hold.takeProfitEnabled?'Bei mindestens '+money(hold.takeProfitNet)+' Papier-USDT modelliertem Gewinn nach Ein- und Ausstiegsgebühren wird die Gewinnmitnahme angefordert.'+(!hold.enabled?' Die Dauerposition ist derzeit ausgeschaltet.':''):'Die Gewinnmitnahme ist ausgeschaltet. Ein- und Ausschalten verändert den festen Einsatz von 100 Papier-USDT nicht.';
  const reason=typeof hold.lastExitReason==='string'?hold.lastExitReason:null;
  el('service-hold-last-exit').hidden=!reason;
  const exitText={'take-profit':'Gewinnmitnahme','manual':'Manuell geschlossen','stop':'Stopp angefordert'}[reason];
  el('service-hold-last-exit').textContent=reason?'Letzter Abschlussgrund: '+(exitText||'Anderer Abschluss; Journal prüfen')+'.':'';

}
function unknownValues() {
  updateDecisions({available:false});updateTradeOverview({available:false});
  updateSettings({available:false});
  el('service-rules').textContent='Aktive Ausführungseinstellungen sind nicht bestätigt. Dienststatus prüfen.';
  token = '';
  healthData = null; health();updateHold(null);
  el('service-parallel-info').textContent='Parallelbetrieb: Dienststand nicht bestätigt.';
  el('service-analysis').textContent='Analyse nicht bestätigt · Dienst nicht erreichbar.';
  el('service-analysis-results').textContent='';
  const incident=el('service-incident');
  if(!incident.hidden&&!incident.textContent.startsWith('Letzter bekannter Stand'))incident.textContent='Letzter bekannter Stand · '+incident.textContent;
  updatePositions({available:false});
  for (const id of ['net', 'fees', 'trades', 'open']) el('service-' + id).textContent = '—';
  for (const cell of document.querySelectorAll('#service-books tr td:nth-child(4)')) {cell.textContent = '—'; cell.classList.remove('gain', 'loss');}
  el('service-net').classList.remove('gain', 'loss');
  signature = '';
}
function health() {
  const now = Date.now(), h = healthData?.health;
  if(healthData){updateHold(healthData,now);liveStatus(healthData,now);updateDecisions(healthData,now);updateTradeOverview(healthData,now);}
  updateDailyRisk(healthData,now);
  const seconds = time => Number.isFinite(time) && now>=time ? Math.floor((now-time)/1000) : null;
  const age = seconds(h?.lastCheck), state = h?.state;
  const delayed = state==='delayed' || (age!==null && age>20);
  el('health-loop').textContent = state==='stopped' ? 'Dienst angehalten' : age===null ? 'Dienstprüfung: nicht bestätigt' :
    'Dienstprüfung: vor '+age+' s'+(delayed?' · verspätet':'');
  el('health-loop').dataset.state = state==='stopped' || delayed ? 'warning' : age===null || state!=='recent' ? 'unknown' : 'fresh';
  for (const [symbol,id] of [['BTCUSDT','health-btc'],['ETHUSDT','health-eth']]) {
    const age = seconds(h?.markets?.[symbol]?.bookRequestedAt), name = symbol==='BTCUSDT'?'BTC':'ETH';
    el(id).textContent = name+'-Kurs: '+(age===null?'nicht bestätigt':age+' s'+(age>10?' · veraltet':''));
    el(id).dataset.state = age===null?'unknown':age>10?'warning':'fresh';
  }
  el('health-filters').textContent = 'Gefilterte Signale: '+(Number.isSafeInteger(h?.filteredSignals)?h.filteredSignals:'—');
  const retry = healthData?.retryUntil;
  const signals = marketSymbols(healthData).map(symbol=>{
    const time=h?.markets?.[symbol]?.signalCandle;
    return symbol.replace(/USDT$/,'')+': '+(Number.isFinite(time)?new Date(time).toLocaleTimeString('de-DE',{timeZone:'Europe/Zurich'}):'—');
  });
  el('health-detail').textContent = !h ? 'Datenstand noch nicht bestätigt.' : Number.isFinite(retry) && retry>now ?
    'Binance-Wartefrist: noch '+Math.ceil((retry-now)/1000)+' s. Ohne frische Kurse sind Ausstiege nicht bestätigt.' :
    'Letzte ausgewertete Kerze · '+signals.join(' · ')+'. Gefilterte Signale zählen Regel/Markt-Kandidaten, keine ausgeführten Trades.';
}
setInterval(health,1000);
function updateDailyRisk(data,now) {
  const line=el('service-daily-risk');
  line.hidden=data?.paperOnly!==true||!Number.isFinite(data.settings?.risk?.sharedDailyLossFraction);
  if(line.hidden)return;
  const risk=data.dailyRisk;
  const valid=risk?.day===new Date(now).toISOString().slice(0,10)&&risk.limit>0&&
    [risk.limit,risk.realizedLosses,risk.openStopRisk,risk.available].every(value=>Number.isFinite(value)&&value>=0);
  line.textContent=valid&&serviceFresh(data,now)?'Tagesrisiko (UTC) · '+money(risk.limit)+' Papier-USDT Budget · '+
    money(risk.realizedLosses)+' realisierte Verluste · '+money(risk.openStopRisk)+' modelliertes Stoprisiko · '+
    money(risk.available)+' für neue Einstiege frei.':'Tagesrisiko aktuell nicht bestätigt.';
}
function mode(state, text) {el('autobot-service').dataset.state = state; el('service-mode').textContent = text;}
function liveStatus(data,now=Date.now()) {
  const view=serviceView(data,now);
  mode(view.state,view.label);
  el('service-status').textContent=view.detail+(view.fresh?' Letzte Dienstprüfung: '+new Date(data.lastTick).toLocaleTimeString('de-DE',{timeZone:'Europe/Zurich'}):'');
  const analysis=data.analysis,fresh=view.analysisFresh;
  const summary=(data.continuousAnalysis===true?'Daueranalyse AN':data.continuousAnalysis===false?'Analyse bei aktiver Automatik':'Analysemodus unbestätigt')+' · '+(Number.isSafeInteger(data.analysisCycles)&&data.analysisCycles>=0?data.analysisCycles:'—')+' abgeschlossene Analyseläufe · '+(fresh?(view.analysisComplete?'aktuell':'teilweise unbestätigt'):'noch nicht aktuell bestätigt');
  if(el('service-analysis').textContent!==summary)el('service-analysis').textContent=summary;
  el('service-analysis-results').textContent=fresh&&analysis ? Object.entries(analysis.reports).map(([name,r])=>{
    const candidates=Array.isArray(r?.candidates)?r.candidates.filter(c=>c&&typeof c==='object'):null;
    const text=r?.status!=='observed'||candidates===null?'Analyse nicht bestätigt':r.profile==='standard'?candidates.filter(c=>['long','short'].includes(c.side)).length+' Regelsignale (Standardprofil)':candidates.filter(c=>c.status==='research-only').length+' Signalkandidaten mit erfüllten Profilbedingungen';
    return name.replace(/USDT$/,'')+': '+text;
  }).join(' · ')+'. Das ist keine Ausführungszusage; Plätze, Verlustsperren und neue Kerzensignale werden getrennt geprüft.' : '';

}
function render(data) {
  if(!data||typeof data!=='object'||Array.isArray(data))throw Error('Ungültiger Dienststand');
  token = typeof data.controlToken==='string'?data.controlToken:token;
  if (data.available!==true) {disable(true); el('service-export').disabled = true; unknownValues(); mode('offline', 'Nicht verfügbar'); el('service-status').textContent = data.error; return;}
  if(!Array.isArray(data.books)||!data.books.every(b=>b&&typeof b==='object'&&!Array.isArray(b)&&typeof b.symbol==='string'&&Object.hasOwn(STRATEGIES,b.strategy)&&(b.position==null||(typeof b.position==='object'&&['long','short'].includes(b.position.side))))||
    !Array.isArray(data.events)||!data.events.every(e=>e&&typeof e==='object'&&e.data&&typeof e.data==='object'))throw Error('Unvollständiger Dienststand');
  updateSettings(data);
  healthData = data; health();
  const incident=data.incident;
  el('service-incident').hidden=!incident;
  if(incident)el('service-incident').textContent=(incident.active?'Störung seit ':'Letzte Störung behoben am ')+new Date(incident.active?incident.startedAt:incident.recoveredAt).toLocaleString('de-DE',{timeZone:'Europe/Zurich'})+' · '+incident.reason;
  el('service-incident').dataset.active=Boolean(incident?.active);
  const risk = data.profile==='scalping-risiko-v1';
  const aggressive = data.profile==='scalping-aggressiv-v1' || risk;
  const scalp = data.profile === 'scalping-v1' || aggressive;
  el('autobot-service').dataset.profile=data.profile || 'standard';
  el('service-profile').textContent = risk ? 'EINSATZEXPERIMENT · 300 USDT · LIVE-PAPIER · eigene Konten' : aggressive ? 'AGGRESSIV · LIVE-PAPIER · Scalping v1 · eigene Konten' : scalp ? 'LIVE-PAPIER · Scalping v1 · getrennte Konten' : 'STANDARD-PAPIER · getrennte Konten';
  el('service-profile').textContent += ' · '+marketSymbols(data).join(', ');
  el('service-rules').textContent=settingsSummary(data.settings);
  updatePositions(data);
  disable(busy);
  const parallel = data.parallel;
  if(parallel){
    if(!parallelDirty) el('service-parallel').value=String(parallel.maxPositions);
    const capacity=data.wallet?' · Gemeinsames Papierkapital im Handelsdashboard':' · Einsatzbudget für '+(parallel.freeEntrySlots ?? parallel.freeSlots)+' weitere Trades vor Risikoprüfung';
    el('service-parallel-info').textContent=parallel.openPositions+' / '+parallel.maxPositions+' Positionslimit'+capacity+' · Einsatz '+money(parallel.amount)+' / '+money(parallel.maxAmount)+' Papier-USDT · Stoprisiko (Modell) '+money(parallel.stopRisk)+' / '+money(parallel.maxStopRisk)+' Papier-USDT';
  } else {el('service-parallel-info').textContent='Parallelgrenze noch nicht bestätigt.';el('service-parallel').disabled=true;el('service-parallel-apply').disabled=true;}
  lastId = data.journalLastId;
  el('service-export').disabled = exporting;
  el('service-net').textContent = money(data.net);
  el('service-net').classList.toggle('gain', Number.isFinite(data.net) && data.net > 0);
  el('service-net').classList.toggle('loss', Number.isFinite(data.net) && data.net < 0);
  el('service-open').textContent = String(data.books.filter(book => book.position).length);
  el('service-fees').textContent = money(data.fees);
  el('service-trades').textContent = String(data.closedTrades);
  const next = JSON.stringify([data.books, data.events, data.journalCount]);
  if (next === signature) return;
  signature = next;
  const rows = data.books.map(book => {
    const row = document.createElement('tr');
    row.dataset.side = book.position?.side || 'flat';
    for (const text of [book.symbol, STRATEGIES[book.strategy], book.position ? book.position.side.toUpperCase() : 'Keine', money(book.net), book.trades, book.decision]) {
      const td = document.createElement('td'); td.textContent = text; row.append(td);
    }
    row.children[3].classList.toggle('gain', Number.isFinite(book.net) && book.net > 0);
    row.children[3].classList.toggle('loss', Number.isFinite(book.net) && book.net < 0);
    return row;
  });
  el('service-books').replaceChildren(...rows);
  el('service-journal-info').textContent = data.journalCount + ' Ereignisse dauerhaft gespeichert.';
  el('service-journal').replaceChildren(...data.events.map(event => {
    const item = document.createElement('li');
    item.textContent = new Date(event.time).toLocaleString('de-DE', {timeZone:'Europe/Zurich'}) + ' · ' + event.type + ' · ' + (event.data.message || (event.data.desiredRunning ? 'Einstiege angefordert' : 'Einstiege aus'));
    return item;
  }));
}
async function read() {
  if (reading) return;
  reading = true;
  const generation = epoch;
  let received=false;
  try {
    const response = await fetch('/api/autobot', {cache: 'no-store', signal: AbortSignal.timeout(6000)});
    if (!response.ok) throw Error();
    const data = await response.json();
    received=true;
    if (generation === epoch) render(data);
  } catch {
    if (generation !== epoch) return;
    disable(true);
    el('service-export').disabled = true;
    el('service-status').textContent = received?'Dienstantwort unvollständig oder ungültig. Überwachung nicht bestätigt; Serverstatus prüfen.':'Dienst nicht erreichbar. Überwachung und Schließung sind nicht bestätigt. Server prüfen.';
    unknownValues();
    mode('offline', received?'Dienststand unbestätigt':'Nicht erreichbar');
  } finally {reading = false;}
}
async function control(action,extra={}) {
  if(busy)return;
  epoch++;
  busy = true; disable(true);
  el('service-control-result').hidden=false;
  el('service-control-result').dataset.state='pending';
  el('service-control-result').textContent='Steuerung wird angefragt …';
  try {
    const response = await fetch('/api/autobot/control', {method: 'POST', signal: AbortSignal.timeout(12000),
      headers: {'Content-Type': 'application/json', 'X-Autobot-Token': token}, body: JSON.stringify({action,...extra})});
    if (!response.ok) throw Error();
    const data=await response.json();
    if(data.available!==true || data.paperOnly!==true ||
      (action==='full-paper' ? data.desiredRunning!==true || data.continuousAnalysis!==true || data.settings?.continuousAnalysis!==true || data.parallel?.maxPositions!==8 || data.settings?.limits?.maxPositions!==8 : action==='parallel' ? data.parallel?.maxPositions!==extra.maxPositions || data.settings?.limits?.maxPositions!==extra.maxPositions : action==='hold-enable' ? data.dauerposition?.enabled!==true : action==='hold-disable' ? data.dauerposition?.enabled!==false : action==='hold-profit-on' ? data.dauerposition?.takeProfitEnabled!==true : action==='hold-profit-off' ? data.dauerposition?.takeProfitEnabled!==false : data.desiredRunning!==(action==='start')))throw Error();
    if(action==='full-paper'){parallelDirty=false;el('service-parallel-edit').textContent='Acht Plätze und Daueranalyse gespeichert. Startwunsch vorgemerkt.';}
    if(action==='parallel'){parallelDirty=false;el('service-parallel-edit').textContent='Parallelgrenze gespeichert. Bestehende Positionen bleiben geschützt.';}
    render(data);
    el('service-control-result').dataset.state='confirmed';
    el('service-control-result').textContent=new Date().toLocaleString('de-DE',{timeZone:'Europe/Zurich'})+' · '+({'full-paper':'Papier-Maximum gespeichert: acht Plätze, Daueranalyse, Startwunsch',start:'Startwunsch gespeichert',pause:'Neue Einstiege pausiert',stop:'Stoppwunsch gespeichert; Schließungen bei frischem Kurs',parallel:'Parallelgrenze gespeichert','hold-enable':'BTC-Dauerposition aktiviert; Öffnung bei frischem Kurs angefordert','hold-disable':'BTC-Dauerposition deaktiviert; Schließung bei frischem Kurs angefordert','hold-profit-on':'Automatische Papier-Gewinnmitnahme eingeschaltet','hold-profit-off':'Gewinnmitnahme ausgeschaltet; Halten-Modus gespeichert'}[action])+'. Aktuellen Zustand darunter beachten.';
  } catch {
    el('service-control-result').dataset.state='unknown';
    el('service-control-result').textContent=new Date().toLocaleString('de-DE',{timeZone:'Europe/Zurich'})+' · Steuerung und Ausführung nicht bestätigt. Aktuellen Dienststatus abgleichen, bevor du erneut steuerst.';
    if(action==='parallel')el('service-parallel-edit').textContent='Speichern nicht bestätigt. Tatsächliche Grenze im Status prüfen.';
  }
  finally {busy = false; await read();}
}
for(const action of controls)el('service-'+action).addEventListener('click',()=>control(action));
el('service-parallel').addEventListener('change',()=>{parallelDirty=el('service-parallel').value!==String(healthData?.parallel?.maxPositions);el('service-parallel-edit').textContent=parallelDirty?'Noch nicht gespeichert.':'Gespeicherte Grenze ausgewählt.';});
el('service-parallel-apply').addEventListener('click',()=>control('parallel',{maxPositions:Number(el('service-parallel').value)}));
el('service-export').addEventListener('click', async () => {
  exporting = true; el('service-export').disabled = true;
  const end = lastId, events = [];
  let after = 0;
  try {
    while (after < end) {
      const response = await fetch('/api/autobot/journal?after=' + after, {cache: 'no-store', signal: AbortSignal.timeout(6000)});
      if (!response.ok) throw Error();
      const page = await response.json();
      if (!Array.isArray(page.events) || page.nextAfter <= after) throw Error();
      events.push(...page.events.filter(event => event.id <= end));
      after = page.nextAfter;
    }
    const hashes=[...new Set(events.flatMap(event=>[event.data?.settingsHash,event.data?.entrySettingsHash,event.data?.trade?.entrySettingsHash]).filter(hash=>typeof hash==='string'&&/^[a-f0-9]{64}$/.test(hash)))];
    const configurations=[],configurationErrors=[];
    const eventsWithoutConfiguration=events.filter(event=>!(/^[a-f0-9]{64}$/).test(event.data?.settingsHash||'')).length;
    for(const hash of hashes){
      try{const response=await fetch('/api/autobot/configuration?hash='+hash,{cache:'no-store',signal:AbortSignal.timeout(6000)});
        if(!response.ok)throw Error('HTTP '+response.status);
        const configuration=await response.json();
        if(configuration.settingsHash!==hash||configuration.settings?.format!=='aban-paper-settings')throw Error('Konfiguration unbestätigt');
        configurations.push(configuration);
      }catch{configurationErrors.push(hash);}
    }
    const blob = new Blob([JSON.stringify({format: 'aban-autobot-journal', paperOnly: true, throughId: end, events,configurations,configurationErrors,eventsWithoutConfiguration}, null, 2)], {type: 'application/json'});
    const url = URL.createObjectURL(blob), link = document.createElement('a');
    link.href = url; link.download = 'papier-autobot-journal.json'; link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    el('service-export-status').textContent = events.length + ' Ereignisse und '+configurations.length+' Konfigurationen für den Download bereitgestellt.'+(configurationErrors.length?' '+configurationErrors.length+' Konfigurationen konnten nicht bestätigt werden; Fingerabdrücke im Bericht beachten.':'')+(eventsWithoutConfiguration?' '+eventsWithoutConfiguration+' ältere Ereignisse ohne Konfigurationszuordnung.':'');
  } catch {el('service-export-status').textContent = 'Journal konnte nicht vollständig geladen werden. Bitte erneut versuchen.';}
  finally {exporting = false; await read();}
});
await read();
setInterval(() => {if (!busy) read();}, 5000);
