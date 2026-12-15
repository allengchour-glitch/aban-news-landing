// Lokale Profile. Die vier Plätze und die Spielerliste sind unabhängig voneinander.
const Profiles=(()=>{
  const key='rift.profiles',names=['','','',''];
  const heroes=new Set(roster.map(h=>h.id));
  const validHero=n=>Number.isInteger(n)&&n>=0&&n<roster.length;
  const clean=s=>typeof s==='string'?s.normalize('NFC').replace(/[\p{Cc}\p{Cf}]/gu,'')
    .replace(/\s+/gu,' ').trim().slice(0,14).replace(/[\uD800-\uDFFF]/gu,'').trimEnd():'';
  const id=s=>clean(s).normalize('NFKC').toUpperCase();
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
    const k=id(name);
    return k?db.players.find(p=>id(p.name)===k):null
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
    const seen=new Set();
    db={players:[],names:['','','',''],legacy:data.legacy?scores(data.legacy):null};
    for(const p of data.players){
      const name=clean(p?.name),k=id(name);
      if(!k||seen.has(k))continue;
      seen.add(k);
      db.players.push({name,hero:validHero(p.hero)?p.hero:0,stats:scores(p.stats)})
    }
    for(let i=0;i<4;i++){
      const name=find(data.names?.[i])?.name;
      if(name&&!db.names.includes(name))db.names[i]=name
    }
  }
  function save(){
    try{
      const raw=JSON.stringify(db);
      localStorage.setItem(key,raw);
      stored=raw;persistent=true;
      saveData('names',db.names)
    }catch{persistent=false}
  }
  function recent(p){
    const i=db.players.indexOf(p);
    if(i!==-1)db.players.splice(i,1);
    db.players.unshift(p);
    save()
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
      db.players.push({name,hero:i,stats:scores(i===0?db.legacy:null)});
      if(i===0)db.legacy=null
    }
    save()
  }
  names.splice(0,4,...db.names);
  function select(i,name,hero){
    if(!Number.isInteger(i)||i<0||i>=4)return null;
    refresh();
    name=clean(name);
    const p=name?(find(name)||{name,hero:validHero(hero)?hero:i,stats:scores(i===0?db.legacy:null)}):null;
    if(i===0&&p)db.legacy=null;
    for(let j=0;j<4;j++){
      if(j===i)names[j]=p?.name||'';
      else names[j]=find(names[j])?.name||'';
      if(j!==i&&names[j]===p?.name)names[j]=''
    }
    db.names=names.slice();
    if(p)recent(p);else save();
    return copy(p)
  }
  function rename(oldName,name){
    refresh();
    const p=find(oldName),other=find(name);
    name=clean(name);
    if(!p||!name||(other&&other!==p))return false;
    for(const slots of [names,db.names])for(let i=0;i<4;i++)if(slots[i]===p.name)slots[i]=name;
    p.name=name;recent(p);return true
  }
  function remove(name){
    refresh();
    const p=find(name);
    if(!p)return false;
    db.players.splice(db.players.indexOf(p),1);
    for(const slots of [names,db.names])for(let i=0;i<4;i++)if(slots[i]===p.name)slots[i]='';
    save();return true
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
    recent(p)
  }
  return {names,clean,list:()=>db.players.map(copy),get:name=>copy(find(name)),select,rename,remove,
    hero:(name,index)=>record(name,index),record,get persistent(){return persistent}}
})();
