;(()=>{
 if(top!==window||!location.pathname.startsWith('/spiele-duell'))return
 const log=s=>console.info('PROBE '+s),wait=t=>new Promise(r=>setTimeout(r,t)),name=GAST?'Tom':'Mia'
 log('Einladung')
 const kontrolle=setInterval(()=>{const s=document.querySelector('#sprachStatus')?.textContent;if(s&&s!==window.alt){window.alt=s;log(s.replace(/[^A-Za-z]/g,''))}},500)
 localStorage.setItem('abanArcade',JSON.stringify({name}))
 localStorage.setItem('abanProfile',JSON.stringify({aktiv:'p1',liste:[{id:'p1',name,bild:0,online:false}]}))
 localStorage.setItem('duoPlatz1.p1',JSON.stringify({raum:TEST,gast:GAST,name:GAST?'Mia':'Tom',verlauf:[]}))
 const rtc=RTCPeerConnection,pcs=[]
 window.RTCPeerConnection=class extends rtc{constructor(c){super({...c,iceTransportPolicy:'relay'});pcs.push(this)}}
 const f=window.fetch
 window.fetch=async(u,o)=>{
   if(String(u).includes('/api/arcade-online'))throw Error('Privat')
   const res=await f(u,o)
   if(String(u).includes('umleitung'))log('TURN'+res.status)
   return res
 }
 const ui=()=>document.querySelector('#koopWechsel')?.shadowRoot, q=s=>document.querySelector(s)||ui()?.querySelector(s)
 async function bis(fn,ms=105000){let end=Date.now()+ms;while(!fn()){if(Date.now()>end)throw Error();await wait(350)}}
 const ton=async()=>{for(let i=0;i<40;i++){for(const p of pcs)if(p.connectionState==='connected')for(const r of (await p.getStats()).values())if(r.type==='inbound-rtp'&&r.kind==='audio'&&r.packetsReceived>0)return r.packetsReceived;await wait(500)}return 0}
 addEventListener('visibilitychange',()=>log(document.hidden?'Hintergrund':'Vordergrund'))
 addEventListener('error',e=>log(e.error?.name||'Seitenfehler'))
 addEventListener('load',async()=>{try{
   log('Start')
   await bis(()=>q('#pick')?.offsetWidth)
   log('Verbunden')
   q('#mikro').click()
   const a=await ton();log('Ton'+a)
   if(!GAST){await wait(3500);q('#pick').click();await bis(()=>q('[data-game=racer]'));q('[data-game=racer]').click()}
   await bis(()=>KoopRaum.spiel==='racer');log('Racer')
   await wait(4000)
   if(!GAST){q('#fold').click();q('#duoWechsel').click();await bis(()=>q('[data-game=sprung]'));q('[data-game=sprung]').click()}
   else{const k=()=>[...ui().querySelectorAll('button')].find(b=>b.textContent==='Gemeinsam wechseln');await bis(k);k().click()}
   await bis(()=>KoopRaum.spiel==='sprung');log('Jump')
   log('Wechsel');await wait(47000)
   const b=await ton();log('Nachher'+b)
   await wait(2000)
   const c=await ton();log('Frisch'+c)
   log('Spiel'+KoopRaum.spiel)
   if(!a||!b||c<=b||KoopRaum.spiel!=='sprung')throw Error()
   log('Fertig')
 }catch(e){log('Fehler'+e.name)}})
})();
