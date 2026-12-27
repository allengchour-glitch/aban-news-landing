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
  const totals=['played','wins','kos','ults','parries','clears','losses','draws','rounds','roundWins',
    'damage','hits','onlinePlayed','onlineWins'];
  const peaks=['combo','arcade','bestStreak','bestDamage'];
  const count=v=>Number.isSafeInteger(v)&&v>=0?v:0;
  const modes=['versus','team','raid','arcade','online'];
  const outcomes=['win','loss','draw'];
  function recentGames(log){
    const games=[],seen=new Set();
    if(!Array.isArray(log))return games;
    for(const raw of log){
      if(!raw)continue;
      let {id,time,hero,stage,mode,result,damage,kos,combo}=raw;
      if(Array.isArray(raw)){
        [id,time,hero,stage,mode,result,damage,kos,combo]=raw;
        mode=modes[mode];result=outcomes[result]
      }
      if(typeof id!=='string'||!/^[a-f0-9]{16}$/.test(id)||seen.has(id)||!validHero(hero)||
        count(time)===0||time>253402300799||!Number.isInteger(stage)||stage<0||stage>=stages.length||
        !modes.includes(mode)||!outcomes.includes(result))continue;
      seen.add(id);
      games.push({id,time,hero,stage,mode,result,damage:count(damage),kos:count(kos),combo:count(combo)});
      if(games.length===10)break
    }
    return games
  }
  function scores(s){
    const out={};
    for(const k of [...totals,...peaks,'streak','streakStart','lastBreak'])out[k]=count(s?.[k]);
    out.heroes=Array.isArray(s?.heroes)?[...new Set(s.heroes.filter(h=>heroes.has(h)))]:[];
    out.byHero=roster.map((_,i)=>{
      const pair=s?.byHero?.[i],played=count(pair?.[0]);
      return [played,Math.min(played,count(pair?.[1]))]
    });
    out.history=recentGames(s?.history);
    return out
  }
  // Im verschlüsselten Spielstand nur die Werte der letzten zehn Kämpfe senden.
  function packed(s){
    return {...s,history:s.history.map(e=>[e.id,e.time,e.hero,e.stage,modes.indexOf(e.mode),
      outcomes.indexOf(e.result),e.damage,e.kos,e.combo])}
  }
  // Neue Zähler seit dem letzten gemeinsamen Stand addieren. Alte Ausgänge
  // bleiben unbekannt, weil früher nur Kämpfe und Siege erfasst wurden.
  function mergeScores(remote,base,local){
    const r=scores(remote),b=scores(base),l=scores(local),out=scores(r);
    const plus=(a,n,p)=>a+Math.max(0,n-p);
    for(const k of totals)out[k]=plus(r[k],l[k],b[k]);
    for(const k of peaks)out[k]=Math.max(l[k],r[k]);
    out.heroes=[...new Set([...r.heroes,...l.heroes])];
    out.byHero=r.byHero.map((pair,i)=>pair.map((v,j)=>plus(v,l.byHero[i][j],b.byHero[i][j])));
    const delta=(s)=>s.history.slice(0,Math.max(0,s.played-b.played));
    const changes=[...delta(l),...delta(r)].sort((x,y)=>y.time-x.time);
    out.history=recentGames([...changes,...r.history,...l.history]);
    if(l.played>b.played&&r.played<=b.played){
      out.streak=l.streak;out.streakStart=l.streakStart;out.lastBreak=l.lastBreak
    }else if(l.played>b.played&&r.played>b.played){
      const allWins=out.wins-b.wins===out.played-b.played;
      // Die Zeitmarken der Serie erhalten auch lange Siegesserien, wenn der
      // letzte verlorene Kampf schon aus dem Verlauf gefallen ist.
      const lastStop=s=>{
        if(s.played-b.played===s.wins-b.wins)return 0;
        return s.lastBreak||delta(s).find(e=>e.result!=='win')?.time||delta(s).at(-1)?.time||0
      };
      const stop=Math.max(lastStop(l),lastStop(r));
      out.lastBreak=stop||b.lastBreak;
      const suffix=s=>{
        const length=Math.min(s.streak,s.played-b.played);
        if(lastStop(s)===stop||s.streakStart>stop)return length;
        return delta(s).slice(0,length).filter(e=>e.time>stop&&e.result==='win').length
      };
      out.streak=allWins?b.streak+out.played-b.played:suffix(l)+suffix(r);
      if(out.played-b.played===changes.length){
        let run=b.streak;
        for(const e of changes.slice().reverse()){
          run=e.result==='win'?run+1:0;
          out.bestStreak=Math.max(run,out.bestStreak)
        }
        out.streak=run
      }
      const starts=[l.streakStart,r.streakStart,...changes.filter(e=>e.result==='win').map(e=>e.time)]
        .filter(t=>t>out.lastBreak);
      out.streakStart=out.streak&&starts.length?Math.min(...starts):0
    }
    out.bestStreak=Math.max(out.streak,out.bestStreak);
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
      db.players.push({id,name,auto:p.auto===true,hero:validHero(p.hero)?p.hero:0,stats:scores(p.stats)})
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
  function select(i,name,hero,auto=false){
    if(!Number.isInteger(i)||i<0||i>=4)return null;
    refresh();
    name=clean(name);
    const existing=find(name);
    const p=name?(existing||{id:newId(),name,auto,hero:validHero(hero)?hero:i,stats:scores(i===0?db.legacy:null)}):null;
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
    p.auto=false;
    replaceName(p,name);recent(p,'update');return true
  }
  function remove(name){
    refresh();
    const p=find(name);
    if(!p)return false;
    db.players.splice(db.players.indexOf(p),1);
    replaceName(p,'');save(p,'remove');return true
  }
  function prepare(i,hero){
    refresh();
    if(!find(names[i])){
      const label='Spieler '+(i+1);
      let name=label;
      for(let n=2;find(name);n++)name=label+' '+n;
      select(i,name,hero,true)
    }
    return find(names[i]).id
  }
  function recordId(id,hero,update){
    refresh();
    const p=lookup(id);
    if(!p)return;
    if(update){
      const s=scores(p.stats);
      update(s);
      p.stats=scores(s)
    }
    if(validHero(hero))p.hero=hero;
    recent(p,'update');
    return copy(p)
  }
  function record(name,hero,update){
    refresh();
    return recordId(find(name)?.id,hero,update)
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
    if(target){
      if(target.name!==name)target.auto=false;
      replaceName(target,name)
    }
    p.hero=snapshot.hero;p.stats=scores(s);
    recent(p);
    return name
  }
  return {names,clean,prepare,recordId,scores,packed,mergeScores,matchId:()=>newId().slice(0,16),
    provisional:name=>!!find(name)?.auto,list:()=>db.players.map(copy),get:name=>copy(find(name)),select,rename,remove,restore,onChange,
    idOf:name=>find(name)?.id||'',byId:id=>{refresh();return copy(lookup(id))},
    hero:(name,index)=>record(name,index),record,get persistent(){return persistent}}
})();
