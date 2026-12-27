// Ein geheimer Spielercode pro Profil. Raumcode und Spielercode bleiben getrennt.
// Vom Spielercode leiten wir zwei unabhängige Schlüssel ab. Der Server erhält
// nur den Zugriffsschlüssel und ein verschlüsseltes Profil mit zufälligem IV.
const CloudSave=(()=>{
  const prefix='rift.vault.',alphabet='ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  const encoder=new TextEncoder(),subtle=globalThis.crypto?.subtle;
  const timers=new Map(),jobs=new Map(),states=new Map(),delays=new Map();
  const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
  const available=()=>!!subtle&&Profiles.persistent;
  const secret=()=>Array.from(crypto.getRandomValues(new Uint8Array(24)),n=>alphabet[n&31]).join('');
  const format=s=>s.match(/.{4}/g).join('-');
  const encode=a=>btoa(String.fromCharCode(...a));
  const decode=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
  const error=status=>Object.assign(new Error('Spielstand'),{status});
  const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
  function load(id){
    try{
      const item=JSON.parse(localStorage.getItem(prefix+id));
      if(/^[A-HJ-NP-Z2-9]{24}$/.test(item?.code)&&Number.isSafeInteger(item.version)){
        for(const profile of [item.base,item.pending?.profile])if(profile?.stats)profile.stats=Profiles.scores(profile.stats);
        return item
      }
    }catch{}
    return null
  }
  function store(id,item){
    if(!id||!Profiles.byId(id))throw error(404);
    localStorage.setItem(prefix+id,JSON.stringify(item))
  }
  function status(id,text){
    states.set(id,text);
    for(const el of document.querySelectorAll('[data-cloud-status]')){
      if(el.dataset.cloudStatus===id)el.textContent=text
    }
  }
  async function keys(code){
    const digest=purpose=>subtle.digest('SHA-256',encoder.encode('RiftRush/v1/'+purpose+'/'+code));
    const key=Array.from(new Uint8Array(await digest('access')),v=>v.toString(16).padStart(2,'0')).join('');
    const aes=await subtle.importKey('raw',await digest('profile'),'AES-GCM',false,['encrypt','decrypt']);
    return {key,aes}
  }
  async function seal(aes,value){
    const iv=crypto.getRandomValues(new Uint8Array(12));
    const data=await subtle.encrypt({name:'AES-GCM',iv},aes,encoder.encode(JSON.stringify(value)));
    return encode([...iv,...new Uint8Array(data)])
  }
  async function unseal(aes,data){
    const bytes=decode(data);
    const json=await subtle.decrypt({name:'AES-GCM',iv:bytes.slice(0,12)},aes,bytes.slice(12));
    const item=JSON.parse(new TextDecoder().decode(json));
    if(!item?.profile?.stats)throw error(400);
    item.profile.stats=Profiles.scores(item.profile.stats);
    return item
  }
  async function request(action,key,version,data){
    const ctl=new AbortController(),timeout=setTimeout(()=>ctl.abort(),9000);
    try{
      const res=await fetch('/api/rift-profil',{method:'POST',mode:'same-origin',redirect:'error',
        credentials:'omit',cache:'no-store',referrerPolicy:'strict-origin',keepalive:true,signal:ctl.signal,
        headers:{'Content-Type':'application/json'},body:JSON.stringify({action,key,version,data})});
      if(!res.ok)throw error(res.status);
      const result=await res.json();
      if(!result.ok||action!=='delete'&&(!Number.isSafeInteger(result.version)||result.version<1))throw error(503);
      return result
    }finally{clearTimeout(timeout)}
  }
  // Bei Änderungen auf zwei Geräten nur die eigenen neuen Kämpfe addieren.
  // Bestwerte und freigeschaltete Helden werden vereinigt.
  function combine(remote,base,local){
    const out={...remote,stats:{...remote.stats}};
    for(const field of ['name','hero'])if(local[field]!==base[field])out[field]=local[field];
    out.stats=Profiles.mergeScores(remote.stats,base.stats,local.stats);
    return out
  }
  function apply(id,profile){
    const was=Profiles.byId(id);
    const positions=playerNames.map(n=>n===was.name);
    const name=Profiles.restore(profile,id);
    if(!name)throw error(400);
    positions.forEach((present,i)=>{
      if(present&&seat(i).hero===was.hero)seat(i).hero=profile.hero
    });
    if(!game){
      page=Math.floor(seat(selected).hero/12);renderMenu();
      if(currentModal==='party'&&positions[0]&&$('#nickname')?.value===was.name&&document.activeElement!==$('#nickname')){
        $('#nickname').value=name;
        Party.open($('#roomCode')?.value||'')
      }
    }
    return Profiles.byId(id)
  }
  function queue(id,ms=850){
    clearTimeout(timers.get(id));
    timers.set(id,setTimeout(()=>{timers.delete(id);sync(id)},ms))
  }
  async function exchange(id){
    const item=load(id);
    if(!item||!Profiles.byId(id))return;
    const {key,aes}=await keys(item.code);
    const current=()=>load(id)?.code===item.code&&Profiles.byId(id);
    let profile=current();
    if(!profile)return;
    if(item.pending||item.version&&same(item.base,profile)){
      let result;
      try{result=await request('read',key)}
      catch(e){if(e.status!==404||item.version)throw e}
      if(result){
        if(result.version<item.version)throw error(409);
        if(result.version>item.version){
          const remote=await unseal(aes,result.data);
          profile=current();if(!profile)return;
          const pending=item.pending?.profile;
          if(pending&&item.pending.op===remote.op){
            item.base=pending
          }else{
            if(game||typeof Room!=='undefined'&&Room.active){
              status(id,'Lokal gespeichert · Abgleich nach Verlassen des Kampfes oder Raums');
              queue(id,8000);return
            }
            // Auch wenn die Bestätigung verloren ging und schon ein weiteres
            // Gerät gespeichert hat, zählt der angekommene Kampf nur einmal.
            const received=pending?.stats.history.some(e=>
              !item.base?.stats.history.some(b=>b.id===e.id)&&remote.profile.stats.history.some(r=>r.id===e.id));
            const base=received?pending:item.base;
            const merged=base?combine(remote.profile,base,profile):remote.profile;
            profile=apply(id,merged);
            item.base=remote.profile;
            if(profile.name!==merged.name)item.base.name=profile.name
          }
          item.version=result.version
        }
      }
      delete item.pending;
      if(!current())return;
      store(id,item)
    }
    profile=current();if(!profile)return;
    if(!same(item.base,profile)){
      const op=secret();
      const data=await seal(aes,{op,profile:{...profile,stats:Profiles.packed(profile.stats)}});
      if(!current())return;
      item.pending={op,profile};store(id,item);
      const result=await request(item.version?'save':'create',key,item.version||undefined,data);
      if(!current())return;
      item.version=result.version;item.base=profile;
      delete item.pending;store(id,item)
    }
    delays.delete(id);
    if(!same(item.base,current()))queue(id,1300);
    else status(id,'Auf dem Server gespeichert')
  }
  function sync(id){
    if(!available()||!load(id))return Promise.resolve();
    if(jobs.has(id))return jobs.get(id);
    clearTimeout(timers.get(id));timers.delete(id);
    status(id,'Wird abgeglichen …');
    const run=()=>exchange(id);
    const task=(navigator.locks?navigator.locks.request('rift-'+id,run):run()).catch(e=>{
      if(!load(id))return;
      if(e.status===404){
        status(id,'Serverstand nicht gefunden · lokal erhalten');return
      }
      const n=(delays.get(id)||0)+1;
      delays.set(id,n);
      status(id,'Lokal gespeichert · neuer Versuch folgt');
      queue(id,Math.min(90000,Math.pow(2,Math.min(n,6))*(e.status===409?600:1500)))
    }).finally(()=>jobs.delete(id));
    jobs.set(id,task);
    return task
  }
  function enable(name){
    const id=Profiles.idOf(name);
    if(!id||!available())return;
    try{
      if(!load(id))store(id,{code:secret(),version:0});
      if(jobs.has(id))jobs.get(id).then(()=>{
        const item=load(id);
        if(item&&!timers.has(id)&&!same(item.base,Profiles.byId(id)))queue(id,1200)
      });
      else sync(id)
    }catch{status(id,'Speicher blockiert · nur lokal')}
  }
  function forget(id){
    clearTimeout(timers.get(id));
    timers.delete(id);states.delete(id);delays.delete(id);
    try{localStorage.removeItem(prefix+id)}catch{}
  }
  async function erase(id){
    if(jobs.has(id))await jobs.get(id);
    clearTimeout(timers.get(id));
    const item=load(id);if(!item)return;
    const {key}=await keys(item.code);
    for(let attempt=0;attempt<3;attempt++){
      try{
        const server=await request('read',key);
        await request('delete',key,server.version);
        break
      }catch(e){
        if(e.status===404)break;
        if(e.status!==429||attempt===2)throw e;
        await pause(1200)
      }
    }
    forget(id)
  }
  async function recover(text){
    const code=text.trim().replace(/[\s-]/g,'').toUpperCase();
    if(!/^[A-HJ-NP-Z2-9]{24}$/.test(code))throw error(400);
    if(!available())throw error(503);
    const known=Profiles.list().map(p=>Profiles.idOf(p.name)).find(id=>load(id)?.code===code);
    if(known){
      await sync(known);
      return Profiles.byId(known)?.name
    }
    const {key,aes}=await keys(code);
    const res=await request('read',key);
    const {profile}=await unseal(aes,res.data);
    const name=Profiles.restore(profile);
    if(!name)throw error(400);
    const id=Profiles.idOf(name);
    store(id,{code,version:res.version,base:Profiles.byId(id)});
    status(id,'Auf dem Server gespeichert');
    return name
  }
  function info(name){
    const id=Profiles.idOf(name),item=load(id);
    return {id,code:item?format(item.code):'',text:states.get(id)||
      (item?.version?'Serverstand verknüpft':item?'Sicherung ausstehend':'Nur lokal gespeichert')}
  }
  Profiles.onChange((id,kind)=>{
    if(kind==='remove'){forget(id);return}
    if(!load(id))return;
    status(id,'Speichern …');
    queue(id)
  });
  function resume(){
    for(const p of Profiles.list()){
      const id=Profiles.idOf(p.name),item=load(id);
      if(item&&(playerNames.includes(p.name)||item.pending||!same(item.base,p)))sync(id)
    }
  }
  addEventListener('online',resume);
  addEventListener('pagehide',()=>{for(const id of timers.keys())sync(id)});
  queueMicrotask(resume);
  return {available,enable,sync,info,recover,erase}
})();
