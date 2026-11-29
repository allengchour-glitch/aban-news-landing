// Diagrammgeometrie und getrennte Anzeigehistorie; keine Handelsentscheidungen.
let changeStates=new WeakMap();
const activeHighlights=new Set();
let motionPreference=null,motionReady=false;
function resetHighlights(){
  for(const state of activeHighlights)state.animation?.cancel();
  activeHighlights.clear();changeStates=new WeakMap();
}
// Markiert nur tatsächlich veränderte Werte. Keine Zwischenwerte, Timer oder Abfragen.
export function highlightChange(node,key,{enabled=true,tone='neutral'}={}){
  if(!node||typeof node.animate!=='function')return false;
  if(!motionReady&&typeof document!=='undefined'){
    motionReady=true;
    motionPreference=typeof matchMedia==='function'?matchMedia('(prefers-reduced-motion: reduce)'):null;
    motionPreference?.addEventListener('change',event=>{if(event.matches)resetHighlights();});
    document.addEventListener('visibilitychange',()=>{if(document.hidden)resetHighlights();});
  }
  const previous=changeStates.get(node);
  const valid=typeof key==='number'?Number.isFinite(key):typeof key==='string'&&key.length>0&&key.length<=512;
  if(enabled!==true||!valid||document.hidden||motionPreference?.matches){
    previous?.animation?.cancel();activeHighlights.delete(previous);changeStates.delete(node);return false;
  }
  if(previous?.key===key)return false;
  previous?.animation?.cancel();activeHighlights.delete(previous);
  const state={key,animation:null};changeStates.set(node,state);
  if(!previous)return false;
  const color=tone==='up'?'#59dfb0':tone==='down'?'#ff8b9c':'#a0bfff';
  state.animation=node.animate([
    {backgroundColor:color+'24',boxShadow:'0 0 0 1px '+color+'55'},
    {backgroundColor:'transparent',boxShadow:'0 0 0 0 '+color+'00'}
  ],{duration:650,easing:'ease-out'});
  activeHighlights.add(state);
  state.animation.addEventListener('finish',()=>activeHighlights.delete(state),{once:true});
  return true;
}

export const CHART_RANGES = Object.freeze({
  '30': Object.freeze({interval:'1m',step:60000,count:30,label:'30 Minuten',candleLabel:'1-Minuten'}),
  '60': Object.freeze({interval:'1m',step:60000,count:60,label:'60 Minuten',candleLabel:'1-Minuten'}),
  '1d': Object.freeze({interval:'5m',step:300000,count:288,label:'24 Stunden',candleLabel:'5-Minuten'}),
  '1w': Object.freeze({interval:'1h',step:3600000,count:168,label:'7 Tage',candleLabel:'1-Stunden'}),
  '1mo': Object.freeze({interval:'4h',step:14400000,count:180,label:'30 Tage',candleLabel:'4-Stunden'}),
  '3mo': Object.freeze({interval:'1d',step:86400000,count:90,label:'90 Tage',candleLabel:'Tages'}),
  '1y': Object.freeze({interval:'1d',step:86400000,count:365,label:'365 Tage',candleLabel:'Tages'})
});
export function chartRange(value) {
  const key=String(value);
  if (!Object.hasOwn(CHART_RANGES,key)) throw Error('Diagrammzeitraum unbekannt.');
  return CHART_RANGES[key];
}
const numeric = value => (typeof value==='number' || (typeof value==='string' && value.trim()!=='')) && Number.isFinite(Number(value));
export function marketModel(rows, now = Date.now(), count = 60) {
  const range=chartRange(count);
  if (!Array.isArray(rows) || !Number.isFinite(now) || !Number.isFinite(new Date(now).getTime())) throw Error('Diagrammdaten fehlen.');
  if (rows.some(r=>!Array.isArray(r) || !numeric(r[0]) || !numeric(r[6]))) throw Error('Diagrammzeit fehlt oder ist ungültig.');
  const selected=rows.filter(r=>Number(r[6]) < now).slice(-range.count);
  if (selected.some(r=>![1,2,3,4].every(i=>numeric(r[i])))) throw Error('Diagrammkurse fehlen oder sind ungültig.');
  const bars = selected.map(r => ({time:Number(r[0]),open:Number(r[1]),high:Number(r[2]),low:Number(r[3]),close:Number(r[4]),end:Number(r[6])}));
  if (bars.length < 2) throw Error('Warte auf abgeschlossene Kerzen.');
  if (bars.some((b,i) => ![b.open,b.high,b.low,b.close].every(v => Number.isFinite(v) && v > 0) ||
      !Number.isInteger(b.time) || b.time < 0 || !Number.isFinite(new Date(b.end).getTime()) || b.end !== b.time + range.step - 1 ||
      b.high < Math.max(b.open,b.low,b.close) || b.low > Math.min(b.open,b.close) ||
      (i && b.time !== bars[i-1].time + range.step))) throw Error('Diagrammkerzen unvollständig oder ungültig.');
  const low = Math.min(...bars.map(b => b.low)), high = Math.max(...bars.map(b => b.high)), scale = high;
  const pad = Math.max((1-low/scale)*.12,.000002), bottom = Math.max(0,low/scale-pad), top = Math.min(1+pad,Number.MAX_VALUE/scale);
  const span = top-bottom, y = value => 178-(value/scale-bottom)/span*158, slot = 550/bars.length;
  const candles = bars.map((b,i) => ({...b,x:14+(i+.5)*slot,openY:y(b.open),closeY:y(b.close),highY:y(b.high),lowY:y(b.low),width:Math.min(7,slot*.55)}));
  const change = (bars.at(-1).close/bars[0].close-1)*100;
  return {candles, ticks:[0,.5,1].map(n => ({y:178-n*158,value:Math.min(Number.MAX_VALUE,(bottom+span*n)*scale)})),
    from:bars[0].time,to:bars.at(-1).end,range,change:Number.isFinite(change)?change:null,up:bars.at(-1).close>=bars[0].close};
}

export function chartTime(value, range='60', detail=false) {
  const spec=typeof range==='object' ? range : chartRange(range);
  if(spec.step===60000)return new Date(value).toLocaleTimeString('de-DE',{timeZone:'Europe/Zurich',hour:'2-digit',minute:'2-digit'});
  const options={timeZone:'Europe/Zurich',day:'2-digit',month:'2-digit'};
  if(spec.count===365 || detail)options.year='numeric';
  if(spec.step<86400000 || detail){options.hour='2-digit';options.minute='2-digit';}
  return new Date(value).toLocaleString('de-DE',options);
}

// Nur Anzeigehistorie: weder Minuten-Signaldaten noch Papierkonten werden hier verändert.
export class ChartHistory {
  constructor({loader,clock=()=>Date.now(),allowed=()=>true,onChange=()=>{}}) {
    this.loader=loader;this.clock=clock;this.allowed=allowed;this.onChange=onChange;
    this.entries=new Map();this.busy=new Set();this.selection='60';
  }
  read(symbol,range=this.selection) {return this.entries.get(symbol+':'+range);}
  select(range) {chartRange(range);this.selection=String(range);}
  refresh(symbol) {
    if(!['BTCUSDT','ETHUSDT'].includes(symbol))throw Error('Diagrammmarkt unbekannt.');
    const key=this.selection, spec=chartRange(key), cacheKey=symbol+':'+key, now=this.clock();
    if(spec.interval==='1m' || !this.allowed() || this.busy.has(symbol))return;
    const old=this.entries.get(cacheKey);
    if(old && now<old.nextTry)return;
    const entry={rows:old?.rows||null,status:'loading',fetchedAt:old?.fetchedAt||null,nextTry:now+60000,error:null};
    this.entries.set(cacheKey,entry);this.busy.add(symbol);this.onChange(symbol,key);
    Promise.resolve().then(()=>this.loader('klines?symbol='+symbol+'&interval='+spec.interval+'&limit='+(spec.count+1))).then(rows=>{
      marketModel(rows,this.clock(),key);
      entry.rows=rows;entry.status='ok';entry.fetchedAt=this.clock();entry.nextTry=this.clock()+60000;
    }).catch(()=>{entry.status='error';entry.error='Verlauf nicht aktuell bestätigt.';entry.nextTry=this.clock()+60000;})
      .finally(()=>{this.busy.delete(symbol);this.onChange(symbol,key);if(this.selection!==key)this.refresh(symbol);});
  }
}

export function renderMarketChart(target, model, mode = 'candles', id = 'market', {fresh=false,priceDigits=2,compact=false}={}) {
  const digits=Number.isSafeInteger(priceDigits)&&priceDigits>=2&&priceDigits<=10?priceDigits:2;
  const number=value=>value.toLocaleString('de-DE',{minimumFractionDigits:digits,maximumFractionDigits:digits});
  const width=compact&&target.clientWidth>0?Math.min(640,Math.max(300,target.clientWidth)):640;
  const plotRight=width-72,scaleX=(plotRight-10)/558,plotX=x=>10+(x-10)*scaleX;
  const key = JSON.stringify({id,mode,digits,width,candles:model.candles,ticks:model.ticks,range:model.range});
  const series=JSON.stringify([id,mode,model.range?.step,model.range?.count]);
  const latestTime=model.candles.at(-1)?.time;
  const previousTimeStamp=Number(target.dataset.latestCandle);
  if(target.dataset.chartSeries!==series||!Number.isFinite(latestTime)||latestTime<previousTimeStamp)
    highlightChange(target,null,{enabled:false});
  highlightChange(target,latestTime,{enabled:fresh,tone:'neutral'});
  target.dataset.chartSeries=series;target.dataset.latestCandle=String(latestTime);
  const time=value=>chartTime(value,model.range), detailTime=value=>chartTime(value,model.range,true);
  if (target.dataset.chartKey === key && target.querySelector('svg')) return;
  const focused = target.querySelector('svg') === document.activeElement;
  const previousTime = Number(target.querySelector('.chart-readout')?.dataset.selectedTime);
  const ns = 'http://www.w3.org/2000/svg';
  const node = (tag,attrs={}) => {const el=document.createElementNS(ns,tag); for(const [k,v] of Object.entries(attrs)) el.setAttribute(k,String(v)); return el;};
  const svg=node('svg',{viewBox:'0 0 '+width+' 220',role:'img','aria-label':(mode==='line'?'Linien':'Kerzen')+'diagramm abgeschlossener '+(model.range?.candleLabel||'1-Minuten')+'-Kerzen in USDT','data-mode':mode});
  const color=model.up?'#58e2b0':'#ff8b9c', gradientId='market-fill-'+id;
  const defs=node('defs'),gradient=node('linearGradient',{id:gradientId,x1:0,y1:0,x2:0,y2:1});
  gradient.append(node('stop',{offset:'0%','stop-color':color,'stop-opacity':'.19'}),node('stop',{offset:'100%','stop-color':color,'stop-opacity':'0'})); defs.append(gradient); svg.append(defs);
  for(const tick of model.ticks) {
    svg.append(node('line',{x1:10,x2:plotRight,y1:tick.y,y2:tick.y,stroke:'#243346','stroke-dasharray':'3 6'}));
    const label=node('text',{x:width-8,y:tick.y+4,fill:'#9aadc4','font-size':10,'text-anchor':'end'}); label.textContent=number(tick.value); svg.append(label);
  }
  const points=model.candles.map(b=>plotX(b.x)+','+b.closeY).join(' ');
  if(mode==='line') {
    const first=model.candles[0],last=model.candles.at(-1);
    svg.append(node('polygon',{points:plotX(first.x)+',178 '+points+' '+plotX(last.x)+',178',fill:'url(#'+gradientId+')'}));
    svg.append(node('polyline',{points,fill:'none',stroke:color,'stroke-width':2,'stroke-linejoin':'round','stroke-linecap':'round'}));
    svg.append(node('circle',{cx:plotX(last.x),cy:last.closeY,r:3,fill:color}));
  } else for(const bar of model.candles) {
    const color=bar.close>=bar.open?'#58e2b0':'#ff8b9c',g=node('g',{'data-candle':bar.time});
    g.append(node('line',{x1:plotX(bar.x),x2:plotX(bar.x),y1:bar.highY,y2:bar.lowY,stroke:color,'stroke-width':1}));
    g.append(node('rect',{x:plotX(bar.x-bar.width/2),y:Math.min(bar.openY,bar.closeY),width:bar.width*scaleX,height:Math.max(1,Math.abs(bar.closeY-bar.openY)),rx:.6,fill:color}));
    const title=node('title'); title.textContent=detailTime(bar.time)+' · O '+number(bar.open)+' · H '+number(bar.high)+' · L '+number(bar.low)+' · C '+number(bar.close); g.append(title); svg.append(g);
  }
  for(const [value,x,anchor] of [[model.from,14,'start'],[(model.from+model.to)/2,290,'middle'],[model.to,562,'end']]) {
    const label=node('text',{x:plotX(x),y:208,fill:'#9aadc4','font-size':10,'text-anchor':anchor}); label.textContent=time(value); svg.append(label);
  }
  // Anzeige ausschließlich aus den vorhandenen abgeschlossenen Kerzen.
  const latest = model.candles.at(-1);
  svg.append(node('line', {x1:10, x2:plotRight, y1:latest.closeY, y2:latest.closeY,
    stroke:color, 'stroke-opacity':'.55', 'stroke-dasharray':'3 4', 'data-last-close':latest.close}));
  svg.append(node('rect', {x:width-66, y:latest.closeY-9, width:64, height:18, rx:3, fill:color}));
  const priceLabel = node('text', {x:width-34, y:latest.closeY+3, fill:'#0b1713', 'font-size':9, 'font-weight':650, 'text-anchor':'middle'});
  priceLabel.textContent = number(latest.close); svg.append(priceLabel);
  const cross = node('g', {'data-crosshair':'', visibility:'hidden', 'pointer-events':'none'});
  const vertical = node('line', {y1:20, y2:178, stroke:'#b4c4da', 'stroke-opacity':'.6', 'stroke-dasharray':'3 3'});
  const horizontal = node('line', {x1:10, x2:plotRight, stroke:'#b4c4da', 'stroke-opacity':'.4', 'stroke-dasharray':'3 3'});
  const dot = node('circle', {r:3, fill:'#e7f0ff', stroke:'#101820', 'stroke-width':1});
  cross.append(vertical, horizontal, dot); svg.append(cross);
  const readout = document.createElement('div'); readout.className = 'chart-readout';
  readout.setAttribute('aria-label', 'Werte der ausgewählten abgeschlossenen Kerze');
  function show(index, selected = true) {
    const bar = model.candles[index];
    readout.replaceChildren(...[[detailTime(bar.time),'Zeit'], [number(bar.open),'O'], [number(bar.high),'H'],
      [number(bar.low),'L'], [number(bar.close),'C']].map(([value, label]) => {
      const field = document.createElement('span'), name = document.createElement('small'), text = document.createElement('strong');
      name.textContent = label; text.textContent = value; field.append(name, text); return field;
    }));
    readout.dataset.selectedTime = bar.time;
    vertical.setAttribute('x1', plotX(bar.x)); vertical.setAttribute('x2', plotX(bar.x));
    horizontal.setAttribute('y1', bar.closeY); horizontal.setAttribute('y2', bar.closeY);
    dot.setAttribute('cx', plotX(bar.x)); dot.setAttribute('cy', bar.closeY);
    cross.setAttribute('visibility', selected ? 'visible' : 'hidden');
    return index;
  }
  const previousIndex = focused ? model.candles.findIndex(bar => bar.time === previousTime) : -1;
  let selected = show(previousIndex >= 0 ? previousIndex : model.candles.length - 1, focused);
  svg.setAttribute('tabindex', '0');
  svg.setAttribute('aria-label', svg.getAttribute('aria-label') + '. Pfeiltasten wählen eine Kerze; Escape zeigt die letzte.');
  svg.addEventListener('pointermove', event => {
    const matrix = svg.getScreenCTM(); if (!matrix) return;
    const point = svg.createSVGPoint(); point.x = event.clientX; point.y = event.clientY;
    const local = point.matrixTransform(matrix.inverse());
    if (local.x < 10 || local.x > plotRight || local.y < 20 || local.y > 178) return;
    const index = model.candles.reduce((best, bar, i) => Math.abs(plotX(bar.x)-local.x) < Math.abs(plotX(model.candles[best].x)-local.x) ? i : best, 0);
    selected = show(index);
  });
  svg.addEventListener('pointerleave', () => {selected = show(model.candles.length-1, false);});
  svg.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
      event.preventDefault(); selected = show(Math.max(0, Math.min(model.candles.length-1, selected+(event.key === 'ArrowLeft' ? -1 : 1))));
    } else if (event.key === 'Escape') selected = show(model.candles.length-1, false);
  });
  target.replaceChildren(svg, readout);
  target.dataset.chartKey = key;
  if (focused) svg.focus({preventScroll:true});
}
