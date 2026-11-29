// Private Daten nur auf ausdrücklichen Abruf, nie im Browser speichern.
const el=id=>document.getElementById(id);
let received=null, retryUntil=0, errorText='', loading=false;
function retryStatus(){
  const remaining=Math.max(0,Math.ceil((retryUntil-performance.now())/1000));
  el('binance-load').disabled=loading || remaining>0;
  el('binance-load').textContent=loading?'Kontodaten werden geladen …':remaining>0?'Warten · '+remaining+' s':'Kontodaten abrufen';
  if(errorText)el('binance-status').textContent=errorText+(remaining>0?' Erneut frühestens in '+remaining+' Sekunden.':' Du kannst erneut abrufen.');
}
function rows(id,values,empty){
  el(id).replaceChildren(...(values.length?values:[[empty]]).map(row=>{
    const tr=document.createElement('tr');
    for(const value of row){const td=document.createElement('td');td.textContent=String(value);tr.append(td);}
    return tr;
  }));
}
function stamp(){
  if(received===null)return;
  const age=Date.now()-received;
  el('binance-stamp').textContent='Empfangen: '+new Date(received).toLocaleString('de-DE',{timeZone:'Europe/Zurich'})+
    (age<0?' · Uhrzeit nicht bestätigt':age>60000?' · älterer Kontostand, erneut abrufen':' · Momentaufnahme, keine laufende Überwachung');
}
setInterval(()=>{stamp();retryStatus();},1000);
el('binance-load').addEventListener('click',async()=>{
  if(loading || performance.now()<retryUntil)return;
  loading=true;errorText='';retryStatus();
  el('binance-load').disabled=true;el('binance-values').hidden=true;received=null;
  for(const id of ['binance-balances','binance-orders','binance-trades'])el(id).replaceChildren();
  el('binance-status').textContent='Echte Spot-Daten werden angefragt …';
  try{
    const response=await fetch('/api/binance/account',{cache:'no-store',signal:AbortSignal.timeout(35000)});
    if(!response.ok)throw Error();
    const data=await response.json();
    if(!data.available){
      errorText=typeof data.error==='string'?data.error:'Kontostand nicht bestätigt.';
      const wait=data.retryAfterSeconds;
      retryUntil=Number.isFinite(wait)&&wait>0 ? performance.now()+wait*1000 : 0;
      return;
    }
    if(data.mode!=='binance-live-spot-readonly'||data.ordersEnabled!==false||!Number.isFinite(data.receivedAt))throw Error();
    rows('binance-balances',data.balances.map(b=>[b.asset,b.free,b.locked]),'Keine positiven Spot-Bestände gemeldet.');
    rows('binance-orders',data.openOrders.map(o=>[o.symbol,o.side,o.type,o.price,o.origQty,o.executedQty]),'Keine offenen Orders in BTCUSDT/ETHUSDT.');
    rows('binance-trades',data.recentTrades.map(t=>[new Date(t.time).toLocaleString('de-DE',{timeZone:'Europe/Zurich'}),t.symbol,t.side,t.price,t.qty,t.commission+' '+t.commissionAsset]),'Keine Ausführungen im abgefragten Fenster.');
    received=data.receivedAt;stamp();el('binance-values').hidden=false;
    el('binance-status').textContent='Echte Binance-Spot-Daten empfangen. Orderausführung bleibt deaktiviert. Abrufe werden für 30 Sekunden zwischengespeichert.';
  }catch{el('binance-status').textContent='Kontostand nicht bestätigt. Lokale Verbindung und Server prüfen.';}
  finally{loading=false;retryStatus();}
});
