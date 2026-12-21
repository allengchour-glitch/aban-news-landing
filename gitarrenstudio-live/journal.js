(() => {
'use strict';
const dateLabel=t=>new Date(t).toLocaleString('de-CH',{dateStyle:'medium',timeStyle:'short'});
// In der Website bleibt jeder bewusst abgelegte Ausschnitt auf dem Gerät.
// Der Windows-Starter wechselt seinen lokalen Port. Dort gehören die Dateien dem Spieler.
function database(){
 return new Promise((resolve,reject)=>{
  const open=indexedDB.open('BeatStudio.Ausschnitte',1);
  open.onupgradeneeded=()=>open.result.createObjectStore('takes',{autoIncrement:true,keyPath:'id'});
  open.onerror=open.onblocked=()=>reject(Error());
  open.onsuccess=()=>resolve(open.result);
 });
}
async function store(command,arg){
 const db=await database();
 try{
  return await new Promise((resolve,reject)=>{
   const tx=db.transaction('takes',command==='getAll'?'readonly':'readwrite');
   const op=tx.objectStore('takes');
   const req=command==='getAll'?op.getAll():op[command](arg);
   tx.oncomplete=()=>resolve(req.result);
   tx.onabort=tx.onerror=()=>reject(Error());
  });
 }finally{db.close()}
}
async function saveTake(windows,blob,label){
 if(!(blob instanceof Blob)||blob.size>8500000||!blob.size)return false;
 try{
  const time=Date.now();
  if(windows){
   const a=document.createElement('a');a.href=URL.createObjectURL(blob);
   a.download='BeatStudio-'+new Date(time).toISOString().slice(0,19).replace(/[T:]/g,'-')+'.wav';
   a.click();setTimeout(()=>URL.revokeObjectURL(a.href),30000);
  }else await store('add',{audio:blob,time,label:String(label||'Freies Spiel').slice(0,70)});
  return true;
 }catch{return false}
}
const safe=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
function monthLabel(day){return new Date(day+'T12:00:00').toLocaleString('de-CH',{month:'long',year:'numeric'})}
function chart(root,s){
 const names=BeatPath.names;
 const counts=Object.keys(names).filter(k=>s.history.some(row=>row.skill===k&&row.score!=null));
 root.innerHTML='<div class="bc-columns"><section class="bc-card"><h2>Deine letzten 14 Tage</h2><div class="bc-bars"></div>'+
  '<p class="bc-help" id="bcCount"></p></section><div class="bc-card"><h2>Messungen</h2><div id="bcTrend"></div></div></div>'+
  '<section class="bc-card"><h2>Monatsvergleich</h2><p class="bc-help" id="bcArchiveInfo"></p>'+
  '<div id="bcTakes" class="bc-columns"></div><p id="bcArchiveNote" role="status"></p></section>'+
  '<section class="bc-card"><h2>Deine letzten Übungen</h2><div id="bcHistory"></div></section>';
 const list=[];
 for(let i=13;i>=0;i--){
  const d=new Date();d.setDate(d.getDate()-i);const key=BeatPath.today(d);
  const n=s.history.filter(r=>r.day===key).length;
  list.push({n,key,done:s.days.includes(key),day:d.getDate()});
 }
 const max=Math.max(...list.map(d=>d.n),1);
 for(const {n,key,done,day} of list){
  const el=document.createElement('div');
  el.title=key+' · '+n+' Einträge';el.setAttribute('aria-label',el.title);
  el.innerHTML='<b>'+(n||'')+'</b><meter min="0" max="'+max+'" value="'+n+'"></meter><span class="'+(done?'bc-hit':'')+'">'+day+'</span>';
  root.querySelector('.bc-bars').append(el);
 }
 const active=list.filter(d=>d.done).length;
 root.querySelector('#bcCount').textContent=active+(active===1?' aktiver Tag':' aktive Tage')+' in 14 Tagen · insgesamt '+s.days.length+(s.days.length===1?' Übungstag':' Übungstage');
 const trend=root.querySelector('#bcTrend');
 if(!counts.length)trend.textContent='Nach einem bewerteten Versuch siehst du hier die Ergebnisse.';
 for(const skill of counts){
  const row=document.createElement('div');row.className='bc-trend';
  const values=s.history.filter(r=>r.skill===skill&&r.score!==null).slice(-8);
  row.innerHTML='<b>'+names[skill]+'</b><div>'+values.map(r=>'<meter min="0" max="100" value="'+r.score+'" title="'+r.day+' · '+r.score+' %"></meter>').join('')+'</div><span>'+values.at(-1).score+' %</span>';trend.append(row);
 }
 if(counts.length)trend.insertAdjacentHTML('beforeend','<p class="bc-help">Bis zu acht Messungen pro Bereich. Rechts steht der letzte Wert. Tempo und Aufgabe können sich unterscheiden.</p>');
 root.querySelector('#bcHistory').innerHTML=s.history.slice(-10).reverse().map(r=>'<article class="bc-entry"><small>'+safe(r.day)+' · '+names[r.skill]+(r.bpm?' · '+r.bpm+' BPM':'')+'</small><b>'+safe(r.label)+'</b><p>'+safe(r.detail)+'</p></article>').join('')||'<p>Hier entsteht dein Übetagebuch.</p>';
}
function journal(root,s,windows){
 chart(root,s);
 const info=root.querySelector('#bcArchiveInfo'),list=root.querySelector('#bcTakes'),note=root.querySelector('#bcArchiveNote');
 const players=[],urls=[];
 let closed=false;
 function release(i){
  if(players[i]){players[i].pause();players[i].removeAttribute('src');players[i].load()}
  if(urls[i])URL.revokeObjectURL(urls[i]);
  urls[i]='';
 }
 function compare(rows){
  if(closed)return;
  for(let i=0;i<2;i++)release(i);
  list.replaceChildren();
  if(!windows&&!rows.length)note.textContent='Unter „Mithören“ kannst du eine eigene Aufnahme für später sichern.';
  else note.textContent='';
  const months=[...new Set(rows.map(r=>BeatPath.today(new Date(r.time)).slice(0,7)))];
  for(const i of [0,1]){
   const box=document.createElement('div');box.className='bc-take';
   const tag=i?'B':'A';
   box.innerHTML='<b>'+tag+'</b><select aria-label="Monat '+tag+'"></select><select aria-label="Aufnahme '+tag+'"></select><audio controls preload="metadata"></audio><div class="bc-row"><label class="bc-label">Datei wählen<input type="file" accept="audio/*" aria-label="Audiodatei '+tag+'"></label><button type="button">Löschen</button></div>';
   list.append(box);
   const [month,pick]=box.querySelectorAll('select'),audio=players[i]=box.querySelector('audio'),del=box.querySelector('button');
   audio.onplay=()=>players[1-i]?.pause();
   function stream(blob){
    release(i);
    if(blob)audio.src=urls[i]=URL.createObjectURL(blob);
    audio.hidden=!blob;
   }
   function select(){
    const data=rows.find(r=>String(r.id)===pick.value);
    stream(data?.audio);del.hidden=!data;
   }
   function options(){
    pick.replaceChildren();
    rows.filter(r=>BeatPath.today(new Date(r.time)).startsWith(month.value)).forEach(r=>pick.add(new Option(dateLabel(r.time)+' · '+r.label,r.id)));
    if(i)pick.selectedIndex=pick.options.length-1;
    select();
   }
   for(const m of months)month.add(new Option(monthLabel(m+'-01'),m));
   month.hidden=pick.hidden=!months.length;
   if(i)month.selectedIndex=months.length-1;
   month.onchange=options;pick.onchange=select;options();
   box.querySelector('input').onchange=e=>{
    const file=e.target.files[0];if(!file)return;
    del.hidden=true;pick.selectedIndex=-1;stream(file);
   };
   del.onclick=async()=>{
    const r=rows.find(row=>String(row.id)===pick.value);
    if(!r||!confirm('Die Aufnahme vom '+dateLabel(r.time)+' auf diesem Gerät löschen?'))return;
    try{await store('delete',r.id);compare(rows.filter(x=>x!==r))}catch{note.textContent='Löschen war nicht möglich.'}
   };
  }
 }
 info.textContent=windows?'Zwei lokal gesicherte Aufnahmen lassen sich hier abwechselnd anhören.':'Aufnahmen bleiben in diesem Browser. Beim Löschen der Websitedaten gehen sie verloren. Du kannst auch zwei eigene Dateien vergleichen.';
 if(windows)compare([]);
 else store('getAll').then(rows=>compare(rows.filter(r=>Number.isFinite(r.time)&&r.audio instanceof Blob).sort((a,b)=>a.time-b.time))).catch(()=>{compare([]);note.textContent='Lokaler Speicher nicht verfügbar. Zwei Dateien kannst du trotzdem vergleichen.'});
 return {close(){closed=true;release(0);release(1)}};
}
globalThis.BeatJournal={saveTake,journal};
})();
