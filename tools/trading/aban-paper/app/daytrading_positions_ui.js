// Reine Anzeige des Dienstzustands. Keine Marktanfragen, Kontoschreibzugriffe oder Handelsaktionen.
import {STRATEGIES} from './daytrading_kern.js';
const el = id => document.getElementById(id);
const number = x => Number.isFinite(x) ? x.toLocaleString('de-DE', {minimumFractionDigits:2, maximumFractionDigits:2}) : '—';
const price = x => Number.isFinite(x) ? x.toLocaleString('de-DE', {maximumFractionDigits:6}) : '—';
let books = [], available = false;
const cards = new Map();
let previousPositions = null, lastActivity = "";
const identity = book => book.symbol+':'+book.strategy+':'+book.position.time+':'+book.position.side;
function motion(node,frames,duration=650) {
  if(!node || document.hidden || matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  for(const animation of node.getAnimations())animation.cancel();
  node.animate(frames,{duration,easing:'cubic-bezier(.2,.8,.2,1)'});
}
const activity=document.createElement('p');
activity.className='trade-activity'; activity.hidden=true;
activity.setAttribute('role','status');
el('positions-status').after(activity);
function field(label, name) {
  const div = document.createElement('div'), dt = document.createElement('dt'), dd = document.createElement('dd');
  dt.textContent = label; dd.dataset.field = name; div.append(dt, dd); return div;
}
function card(book) {
  const article = document.createElement('article'); article.className = 'position-ticket';
  const heading = document.createElement('div'); heading.className = 'row';
  const title = document.createElement('h4'); title.textContent = ({BTCUSDT:'Bitcoin',ETHUSDT:'Ethereum'}[book.symbol] || book.symbol) + (['BTCUSDT','ETHUSDT'].includes(book.symbol) ? ' · '+book.symbol : '');
  const side = document.createElement('span'); side.dataset.field = 'side'; side.className = 'position-side'; heading.append(title, side);
  const strategy = document.createElement('p'); strategy.className = 'position-strategy'; strategy.textContent = STRATEGIES[book.strategy];
  const profit = document.createElement('div'); profit.className = 'position-result';
  const label = document.createElement('small'); label.textContent = 'Position netto · Papier-USDT';
  const value = document.createElement('strong'); value.dataset.field = 'net'; profit.append(label, value);
  const metrics = document.createElement('dl'); metrics.className = 'position-values';
  for (const [label, name] of [['Einstieg','entry'], ['Ausstiegskurs','quote'], ['Stoppreis','stop'], ['Gewinnziel','target']]) metrics.append(field(label,name));
  const track = document.createElement('div'); track.className = 'position-price-track'; track.setAttribute('aria-hidden','true');
  const marker = document.createElement('i'); marker.dataset.field = 'marker'; track.append(marker);
  const clock = document.createElement('p'); clock.className = 'position-time'; clock.dataset.field = 'clock';
  const freshness = document.createElement('small'); freshness.dataset.field = 'freshness';
  const timer=document.createElement('div');timer.className='position-timer';timer.setAttribute('aria-hidden','true');
  const fill=document.createElement('i');fill.dataset.field='timer';timer.append(fill);
  article.append(heading,strategy,profit,metrics,track,clock,timer,freshness);
  return article;
}
function refresh(now = Date.now()) {
  const market = el('position-market').value, side = el('position-side').value;
  const open = books.filter(b => b.position);
  const shown = open.filter(b => (market === 'all' || b.symbol === market) && (side === 'all' || b.position.side === side));
  const message = !available ? 'Dienst nicht erreichbar · letzter Positionsstand; keine aktuelle Bewertung.' :
    !open.length ? 'Keine offenen Papierpositionen.' : !shown.length ? 'Keine Position für diese Auswahl.' : shown.length + ' von ' + open.length + ' offenen Papierpositionen';
  if (el('positions-status').textContent !== message) el('positions-status').textContent = message;
  const keys = new Set();
  let index = 0;
  for (const book of shown) {
    const key = book.symbol + ':' + book.strategy; keys.add(key);
    let view = cards.get(key);
    if (!view) {view = card(book); cards.set(key,view); el('position-cards').append(view);}
    const container = el('position-cards');
    if (container.children[index] !== view) container.insertBefore(view,container.children[index] || null);
    index++;
    const p = book.position, q = book.quote;
    const fresh = available && q && Number.isFinite(q.time) && Number.isFinite(q.bookRequestedAt) &&
      now-q.time >= 0 && now-q.time <= 10000 && now-q.bookRequestedAt >= 0 && now-q.bookRequestedAt <= 10000;
    const exit = fresh ? (p.side === 'long' ? q.bid : q.ask) : null;
    const net = fresh ? book.openNet : null;
    const fields = Object.fromEntries([...view.querySelectorAll('[data-field]')].map(node => [node.dataset.field,node]));
    view.dataset.side = p.side;
    fields.side.textContent = p.side.toUpperCase();
    const oldNet=fields.net.dataset.value;
    if(Number.isFinite(net) && oldNet!==undefined && oldNet!==String(net))motion(fields.net,[{transform:'translateY(-3px)',opacity:.4},{transform:'translateY(0)',opacity:1}],450);
    if(Number.isFinite(net))fields.net.dataset.value=String(net);else delete fields.net.dataset.value;
    fields.net.textContent = number(net); fields.net.classList.toggle('gain',Number.isFinite(net) && net > 0); fields.net.classList.toggle('loss',Number.isFinite(net) && net < 0);
    for (const name of ['entry','stop','target']) fields[name].textContent = price(p[name]);
    fields.quote.textContent = price(exit);
    fields.marker.hidden = !fresh || !Number.isFinite(exit) || p.target === p.stop;
    if (!fields.marker.hidden) fields.marker.style.left = Math.max(0,Math.min(100,(exit-p.stop)/(p.target-p.stop)*100)) + '%';
    const remaining = p.maxMinutes > 0 ? p.time + p.maxMinutes*60000-now : null;
    fields.timer.style.width=remaining===null?'0%':Math.max(0,Math.min(100,remaining/(p.maxMinutes*60000)*100))+'%';
    fields.clock.textContent = book.pendingClose ? 'Schließung vorgemerkt · frischen Ausstiegskurs abwarten' :
      remaining === null ? 'Kein Zeitlimit' : remaining <= 0 ? 'Zeitlimit erreicht · Ausstieg abwarten' :
      'Zeitlimit in ' + Math.floor(remaining/60000) + ':' + String(Math.floor(remaining%60000/1000)).padStart(2,'0');
    fields.freshness.textContent = fresh ? 'Buchkurs · ' + new Date(q.time).toLocaleTimeString('de-DE', {timeZone:'Europe/Zurich'}) : 'Kein frischer Ausstiegskurs · Bewertung ausstehend';
  }
  for (const [key,view] of cards) if (!keys.has(key)) {view.remove(); cards.delete(key);}
}
export function updatePositions(data) {
  available = Boolean(data?.available);
  let opened=[],closed=[];
  if (available) {
    books = data.books;
    const current=new Map(books.filter(b=>b.position).map(b=>[identity(b),b]));
    if(previousPositions){
      opened=[...current].filter(([key])=>!previousPositions.has(key)).map(([,b])=>b);
      closed=[...previousPositions].filter(([key])=>!current.has(key)).map(([,b])=>b);
    }
    previousPositions=current;
  }
  refresh();
  if(opened.length || closed.length){
    activity.hidden=false;
    activity.textContent='Letzte beobachtete Änderung · '+new Date().toLocaleTimeString('de-DE',{timeZone:'Europe/Zurich'})+' · Papierpositionen: '+
      [opened.length?opened.length+' neu ('+opened.map(b=>b.symbol+' '+b.position.side.toUpperCase()).join(', ')+')':'',closed.length?closed.length+' seit letztem bestätigten Stand beendet':''].filter(Boolean).join(' · ');
    lastActivity=activity.textContent;
    motion(activity,[{opacity:0,transform:'translateY(6px)'},{opacity:1,transform:'translateY(0)'}]);
    for(const book of opened)motion(cards.get(book.symbol+':'+book.strategy),[{opacity:0,transform:'translateY(16px) scale(.97)'},{opacity:1,transform:'translateY(0) scale(1)'}],800);
  }
  if(available && lastActivity)activity.textContent=lastActivity;
  if(!available && !activity.hidden)activity.textContent='Dienst nicht erreichbar · Handelsaktivität nicht bestätigt.';
}
for (const id of ['position-market','position-side']) el(id).addEventListener('change',() => refresh());
setInterval(() => refresh(),1000);
