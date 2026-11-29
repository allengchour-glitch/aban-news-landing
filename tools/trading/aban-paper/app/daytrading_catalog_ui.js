// Marktübersicht: keine Handelsaktion und keine private Kontoabfrage.
const el=id=>document.getElementById(id);
let items=[];
function render(){
 const category=el('catalog-category').value;
 const selected=items.filter(i=>category==='all'||i.category===category);
 el('catalog-items').replaceChildren(...selected.map(item=>{
  const card=document.createElement('article');card.className='catalog-item';
  const title=document.createElement('h3');title.textContent=item.name+' · '+item.symbol;
  const status=document.createElement('strong');status.dataset.state=item.state;
  status.textContent=item.state==='configured'?'Im Papierdienst konfiguriert':item.state==='candidate'?'Kandidat · Scan erforderlich':'Nur Kursbeobachtung · Handelsanbindung fehlt';
  const detail=document.createElement('p');detail.textContent=item.detail;
  const currency=document.createElement('small');currency.textContent=item.currency+' · keine Echtgeldorders';
  const observe=document.createElement('button');observe.type='button';observe.textContent='Kurs & Statistik →';
  observe.setAttribute('aria-label',item.name+' · Kurs und Statistik ansehen');
  observe.addEventListener('click',()=>window.dispatchEvent(new CustomEvent('aban-observe-market',{detail:{symbol:item.symbol}})));
  card.append(title,status,detail,currency,observe);return card;
 }));
 el('catalog-count').textContent=selected.length+' Instrumente in dieser Ansicht';
}
async function load(){
 const button=el('catalog-load');button.disabled=true;items=[];render();
 el('catalog-status').textContent='Marktumfang wird geprüft …';
 try{
  const response=await fetch('/api/markets/catalog',{cache:'no-store',signal:AbortSignal.timeout(10000)});
  if(!response.ok)throw Error();const data=await response.json();
  if(data.format!=='aban-market-catalog'||data.paperOnly!==true||!Array.isArray(data.items))throw Error();
  items=data.items;render();el('catalog-status').textContent=(data.scanError?data.scanError+' ':'')+data.notice;
 }catch{el('catalog-status').textContent='Marktumfang nicht bestätigt. Erneut prüfen; keine Verbindung zugesagt.';}
 finally{button.disabled=false;}
}
el('catalog-load').addEventListener('click',load);el('catalog-category').addEventListener('change',render);
load();
