// Lokale Profile. Die vier Plätze und die Spielerliste sind unabhängig voneinander.
const Profiles=(()=>{
  const key='rift.profiles',names=['','','',''];
  const heroes=new Set(roster.map(h=>h.id));
  const validHero=n=>Number.isInteger(n)&&n>=0&&n<roster.length;
  const clean=s=>typeof s==='string'?s.normalize('NFC').replace(/[\p{Cc}\p{Cf}]/gu,'')
    .replace(/\s+/gu,' ').trim().slice(0,14).replace(/[\uD800-\uDFFF]/gu,'').trimEnd():'';
  const fold=s=>clean(s).normalize('NFKC').toUpperCase();
  const listeners=new Set();
  function onChange(fn){
    listeners.add(fn);
    return ()=>listeners.delete(fn)
  }
  const fields=['played','wins','kos','combo','arcade','clears','ults','parries'];
  function scores(s){
    const out={};
    for(const k of fields)out[k]=Number.isSafeInteger(s?.[k])&&s[k]>=0?s[k]:0;
    out.heroes=Array.isArray(s?.heroes)?[...new Set(s.heroes.filter(h=>heroes.has(h)))]:[];
    return out
  }
  const copy=p=>p?{name:p.name,hero:p.hero,stats:scores(p.stats)}:null;
  let db,stored,persistent=true;
  function find(name){
    const k=fold(name);
    return k?db.players.find(p=>fold(p.name)===k):null
  }
  const lookup=id=>db.players.find(p=>p.id===id);
  function newId(){
    const bytes=new Uint8Array(16);
    let id;
    do{
      if(globalThis.crypto?.getRandomValues)crypto.getRandomValues(bytes);
      else for(let i=0;i<bytes.length;i++)bytes[i]=Math.floor(Math.random()*256); // Test-VM
      id=Array.from(bytes,n=>n.toString(16).padStart(2,'0')).join('')
    }while(lookup(id));
    return id
  }
  // Weitere Tabs dürfen ihre eigenen Plätze behalten. Beim Speichern zuerst
  // Änderungen an der gemeinsamen Liste einlesen, damit kein Ergebnis verloren geht.
  function refresh(){
    if(!persistent)return;
    let raw;
    try{raw=localStorage.getItem(key)}catch{persistent=false;return}
    if(raw===stored)return;
    stored=raw;
    let data;
    try{data=JSON.parse(raw)}catch{return}
    if(!Array.isArray(data?.players))return;
    const seen=new Set(),ids=new Set(),active=db&&names.map(name=>find(name)?.id);
    let migrated=false;
    db={players:[],names:['','','',''],legacy:data.legacy?scores(data.legacy):null};
    for(const p of data.players){
      const name=clean(p?.name),k=fold(name);
      if(!k||seen.has(k))continue;
      seen.add(k);
      let id=p.id;
      if(typeof id!=='string'||!/^[0-9a-f]{32}$/.test(id)||ids.has(id)){
        id=newId();migrated=true
      }
      ids.add(id);
      db.players.push({id,name,hero:validHero(p.hero)?p.hero:0,stats:scores(p.stats)})
    }
    for(let i=0;i<4;i++){
      const name=find(data.names?.[i])?.name;
      if(name&&!db.names.includes(name))db.names[i]=name;
      if(active)names[i]=lookup(active[i])?.name||''
    }
    if(migrated)save()
  }
  function save(p,kind){
    try{
      const raw=JSON.stringify(db);
      localStorage.setItem(key,raw);
      stored=raw;persistent=true;
      saveData('names',db.names)
    }catch{persistent=false}
    if(kind)for(const fn of listeners)fn(p.id,kind)
  }
  function recent(p,kind){
    const i=db.players.indexOf(p);
    if(i!==-1)db.players.splice(i,1);
    db.players.unshift(p);
    save(p,kind)
  }
  refresh();
  if(!db){
    // Die alte Gerätebilanz nur einmal an das erste Profil von P1 übergeben.
    const old=loadData('stats',null),previous=loadData('names',null);
    const slots=Array.isArray(previous)?previous:[globalThis.AbanArcade?.profile?.()?.name];
    db={players:[],names:['','','',''],legacy:old?scores(old):null};
    for(let i=0;i<4;i++){
      const name=clean(slots[i]);
      if(!name||find(name))continue;
      db.names[i]=name;
      db.players.push({id:newId(),name,hero:i,stats:scores(i===0?db.legacy:null)});
      if(i===0)db.legacy=null
    }
    save()
  }
  names.splice(0,4,...db.names);
  function select(i,name,hero){
    if(!Number.isInteger(i)||i<0||i>=4)return null;
    refresh();
    name=clean(name);
    const existing=find(name);
    const p=name?(existing||{id:newId(),name,hero:validHero(hero)?hero:i,stats:scores(i===0?db.legacy:null)}):null;
    if(i===0&&p)db.legacy=null;
    for(let j=0;j<4;j++){
      if(j===i)names[j]=p?.name||'';
      else names[j]=find(names[j])?.name||'';
      if(j!==i&&names[j]===p?.name)names[j]=''
    }
    db.names=names.slice();
    if(p)recent(p,existing?null:'create');else save();
    return copy(p)
  }
  function replaceName(p,name){
    for(const slots of [names,db.names])for(let i=0;i<4;i++)if(slots[i]===p.name)slots[i]=name;
    p.name=name
  }
  function rename(oldName,name){
    refresh();
    const p=find(oldName),other=find(name);
    name=clean(name);
    if(!p||!name||(other&&other!==p))return false;
    replaceName(p,name);recent(p,'update');return true
  }
  function remove(name){
    refresh();
    const p=find(name);
    if(!p)return false;
    db.players.splice(db.players.indexOf(p),1);
    replaceName(p,'');save(p,'remove');return true
  }
  function record(name,hero,update){
    refresh();
    const p=find(name);
    if(!p)return;
    if(update){
      const s=scores(p.stats);
      update(s);
      p.stats=scores(s)
    }
    if(validHero(hero))p.hero=hero;
    recent(p,'update')
  }
  // Die Geräte-ID kommt nie aus der Sicherung. Nur eine explizite lokale
  // Zuordnung darf ein vorhandenes Profil ersetzen, auch bei gleichem Namen.
  function restore(snapshot,id=''){
    const base=clean(snapshot?.name),s=snapshot?.stats;
    if(!base||!validHero(snapshot.hero)||!s||!fields.every(k=>Number.isSafeInteger(s[k])&&s[k]>=0)||
      !Array.isArray(s.heroes)||!s.heroes.every(h=>heroes.has(h)))return '';
    refresh();
    const target=id===''?null:lookup(id);
    if(id!==''&&!target)return '';
    const used=new Set(db.players.filter(p=>p!==target).map(p=>fold(p.name)));
    let name=base;
    for(let n=2;used.has(fold(name));n++){
      const suffix=' '+n;
      name=clean(base.slice(0,14-suffix.length))+suffix
    }
    const p=target||{id:newId(),name};
    if(target)replaceName(target,name);
    p.hero=snapshot.hero;p.stats=scores(s);
    recent(p);
    return name
  }
  return {names,clean,list:()=>db.players.map(copy),get:name=>copy(find(name)),select,rename,remove,restore,onChange,
    idOf:name=>find(name)?.id||'',byId:id=>{refresh();return copy(lookup(id))},
    hero:(name,index)=>record(name,index),record,get persistent(){return persistent}}
})();
