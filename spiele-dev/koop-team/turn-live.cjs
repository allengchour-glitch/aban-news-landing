// Zwei unabhängige Rechner, kein öffentlicher Arcade-Eintrag. Keine Adressen oder Zugangsdaten ausgeben.
const {chromium}=require('playwright-core');
const {createHmac}=require('node:crypto');
const assert=require('node:assert/strict');
const gast=process.env.ROLLE==='Gast',raum=process.env.SITZUNG;
let browser,phase='Start';
function schritt(s){phase=s;console.log(s)}
(async()=>{
  assert.match(raum,/^[a-f0-9]{32}$/);
  browser=await chromium.launch({channel:'chrome',args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream','--autoplay-policy=no-user-gesture-required','--enable-unsafe-swiftshader']});
  const ctx=await browser.newContext({viewport:{width:gast?360:390,height:800},hasTouch:true,isMobile:true,locale:'de-CH',serviceWorkers:'block'});
  await ctx.route('**/api/arcade-online*',r=>r.abort());
  await ctx.route('**/api/umleitung',async r=>{
    await new Promise(resolve=>setTimeout(resolve,1200));
    await r.continue();
  });
  await ctx.addInitScript(({raum,gast})=>{
    if(window!==top)return;
    const name=gast?'Tom':'Mia';
    localStorage.setItem('abanArcade',JSON.stringify({name}));
    localStorage.setItem('abanProfile',JSON.stringify({aktiv:'p1',liste:[{id:'p1',name,bild:0,online:false}]}));
    localStorage.setItem('duoPlatz1.p1',JSON.stringify({raum,gast,name:gast?'Mia':'Tom',verlauf:[]}));
    const RTC=window.RTCPeerConnection;
    window.verbindungen=[];
    window.RTCPeerConnection=class extends RTC{
      constructor(config={}){
        const iceServers=(config.iceServers||[]).flatMap(s=>{
          const urls=[].concat(s.urls).filter(u=>/^turns?:turn\.cloudflare\.com:/.test(u)&&
            (gast?u.endsWith(':443?transport=tcp'):u.endsWith(':3478?transport=udp')));
          return urls.length?[{...s,urls}]:[];
        });
        super({...config,iceServers,iceTransportPolicy:'relay'});
        this.mitTurn=iceServers.length>0;
        window.verbindungen.push(this);
        this.addEventListener('icecandidate',e=>{if(e.candidate?.type==='relay')console.info('TURN-Adresse erhalten')});
        this.addEventListener('icecandidateerror',e=>console.info('ICE-Code '+e.errorCode));
      }
      createDataChannel(...args){
        if(!this.mitTurn&&args[0]!=='_PEERJSTEST')window.zuFrueh=true;
        return super.createDataChannel(...args);
      }
    };
  },{raum,gast});
  const p=await ctx.newPage();
  p.setDefaultTimeout(60000);
  p.on('console',m=>{if(/^(TURN-Adresse erhalten|ICE-Code \d+)$/.test(m.text()))console.log(m.text())});
  p.on('pageerror',e=>console.log('Seitenfehler',e.name));
  schritt(gast?'TLS 443':'UDP 3478');
  if(gast)await p.waitForTimeout(5500);
  await p.goto('https://abannews.com/spiele-duell#duo',{waitUntil:'domcontentloaded'});
  const ip=await p.evaluate(async()=>/^ip=(.+)$/m.exec(await (await fetch('/cdn-cgi/trace')).text())?.[1]);
  assert(ip);
  const netz=createHmac('sha256',raum).update(ip.includes(':')?ip.split(':').slice(0,3).join(':'):ip.split('.').slice(0,3).join('.')).digest('hex').slice(0,20);
  schritt('Raum öffnen');
  const start=Date.now();
  await p.waitForSelector('#pick:visible',{timeout:110000});
  console.log('Raum bereit nach',Date.now()-start,'ms');
  assert(!await p.evaluate(()=>window.zuFrueh),'Datenkanal ohne TURN gestartet');
  const lobby=async t=>{await p.fill('#message',t);await p.tap('#chat button')};
  const warten=t=>p.locator('#log').getByText(t).first().waitFor();
  await lobby((gast?'B-':'A-')+netz);
  const peer=await p.locator('#log').getByText(gast?/A-[a-f0-9]{20}/:/B-[a-f0-9]{20}/).first().innerText();
  assert(!peer.includes(netz));
  console.log('Verschiedene Netzpräfixe bestätigt');
  const stadt='https://abannews.com/city-empire'
  async function profil(name,hash=''){
    const c=await browser.newContext({viewport:{width:370,height:805},isMobile:true,hasTouch:true,serviceWorkers:'block'})
    await c.route('**/api/arcade-online*',r=>r.abort())
    await c.addInitScript(name=>{
      localStorage.setItem('abanProfile',JSON.stringify({aktiv:'p1',liste:[{id:'p1',name,bild:0,online:false}]}))
      navigator.share=async obj=>{window.link=obj.url}
      const PC=RTCPeerConnection
      window.pcs=[]
      window.RTCPeerConnection=class extends PC{
        constructor(cfg){super({...cfg,iceTransportPolicy:'relay'});pcs.push(this)}
      }
      if(window===top){
        document.addEventListener('load',e=>{
          if(!e.target.src?.includes('/js/mp.js'))return
          const v=window.MP
          const f=v.joinMehr
          v.joinMehr=(...args)=>{
            const w=f(...args)
            w.onMessage(m=>{if(m?.art==='stadt')window.stand=m.stand})
            return w
          }
          const h=v.mehrHost
          v.mehrHost=(...args)=>{
            const w=h(...args),send=w.sendAn
            w.sendAn=(k,m)=>{if(m.art==='stadt')window.stand=m.stand;send(k,m)}
            return w
          }
        },true)
      }
    },name)
    const t=await c.newPage()
    t.setDefaultTimeout(95000)
    t.on('pageerror',e=>console.log(name,e.name,e.message.slice(0,60)))
    await t.goto(stadt+hash,{waitUntil:'domcontentloaded'})
    return t
  }
  const tap=(u,t)=>u.getByText(t,{exact:true}).first().tap()
  let x,y,hash
  schritt('Vier Spieler · Einladung')
  if(!gast){
    x=await profil('Mia')
    await x.tap('#gruppe')
    await tap(x,'Einladungslink teilen')
    hash=await x.evaluate(()=>new URL(link).hash)
    await lobby('Tisch'+hash)
    await x.locator('#blatt').filter({hasText:'Tom'}).waitFor()
    y=await profil('Ada',hash)
    await x.locator('#blatt').filter({hasText:'Ada'}).waitFor()
    await lobby('Drei')
    await x.locator('#blatt').filter({hasText:'Jan'}).waitFor()
    await tap(x,'Spiel einstellen')
    await x.getByRole('combobox',{name:'Karte'}).selectOption('1')
    await tap(x,'Stadt eröffnen')
  }else{
    const einladung=await p.locator('#log').getByText(/Tisch#tisch=/).first().innerText()
    hash=einladung.match(/#tisch=[a-f0-9]{32}\.[A-Z]{4}\.\d/)[0]
    x=await profil('Tom',hash)
    await warten('Drei')
    y=await profil('Jan',hash)
  }
  const beide=fn=>Promise.all([x,y].map(fn))
  await beide(u=>u.waitForSelector('canvas[aria-label*="24 Feldern"]'))
  schritt('4 Plätze · 24 Felder')
  async function ziehen(u){
    await tap(u,'Würfeln')
    const kauf=u.locator('#aktionen button').filter({hasText:/^Kaufen/}),ende=u.getByText('Zug beenden',{exact:true})
    await kauf.or(ende).first().waitFor()
    if(await kauf.count())await kauf.first().tap()
    await ende.tap()
  }
  if(gast){
    await x.getByText('Würfeln',{exact:true}).waitFor()
    schritt('App-Wechsel · 20 Sekunden')
    const tab=await x.context().newCDPSession(x)
    await x.evaluate(()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))})
    await x.context().setOffline(true)
    await tab.send('Page.setWebLifecycleState',{state:'frozen'})
    await x.waitForTimeout(20000)
    await tab.send('Page.setWebLifecycleState',{state:'active'})
    await x.context().setOffline(false)
    await x.evaluate(()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))})
    await x.waitForTimeout(1500)
  }
  await ziehen(x);await ziehen(y)
  await beide(u=>u.locator('#daten').filter({hasText:'Runde 2 / 30'}).waitFor())
  schritt("Runde 2 · Vergleich")
  const stand=()=>beide(u=>u.evaluate(()=>{const s=window.stand;return [s.id,s.rev,s.land,s.leute.map(p=>[p.name,p.pos,p.geld]),s.zug,s.runde]}))
  const vorher=await stand()
  assert.deepEqual(...vorher)
  assert.equal(vorher[0][2].length,24)
  assert.equal(vorher[0][3].length,4)
  schritt('Runde 2 · Konten und Grundstücke stimmen überein')
  await lobby('Stand '+Number(gast))
  await warten('Stand '+Number(!gast))
  let fehler=0
  for(const key of ["traumhaus", "jump"]){
    schritt('Start '+key)
    if(key==='jump'){
      if(gast){await x.tap('#wechsel');await tap(x,'Spiel wechseln')}
      else await x.locator('#blatt').filter({hasText:'Vorschlag · Neon Jump'}).waitFor()
      await x.tap('[data-ziel="jump"]')
      console.log(gast?'Gast schlägt vor':'Host bestätigt')
    }else if(!gast){
      await x.tap('#wechsel');await tap(x,'Spiel wechseln');await x.tap('[data-ziel="'+key+'"]')
    }
    try{
      await beide(u=>u.waitForSelector('.gastspiel[data-aktiv="'+key+'"]',{timeout:key==="traumhaus"?105000:65000}))
      schritt(key+' · 4 Spieler')
      if(key==='traumhaus'){
        const haus=u=>u.frames().find(f=>f.url().includes('/traumhaus'))
        const zeit=await beide(u=>haus(u).evaluate(()=>[Math.round(performance.now()),__th.lobby().spieler.length,__th.laeuft(),__th.last().dreiecke]))
        console.log('Haus sichtbar',zeit)
        assert(zeit.every(z=>z[1]===4&&z[2]))
        if(gast){
          for(const u of [x,y])await haus(u).evaluate(()=>MP.joinMehr().send({t:'kauf',id:'bluete',x:21,y:14,r:0}))
        }
        await beide(u=>haus(u).waitForFunction(()=>__th.furnIds().bluete===1,null,{timeout:70000}))
        console.log('Doppelkauf · eine Blüteninsel')
      }
      if(key==='traumhaus'&&gast){
        const tab=await x.context().newCDPSession(x)
        await x.evaluate(()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))})
        const haus=x.frames().find(f=>f.url().includes('/traumhaus'))
        await haus.evaluate(()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))})
        await x.context().setOffline(true)
        await tab.send('Page.setWebLifecycleState',{state:'frozen'})
        await x.waitForTimeout(15000)
        await tab.send('Page.setWebLifecycleState',{state:'active'})
        await x.context().setOffline(false)
        await x.evaluate(()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))})
        await haus.evaluate(()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))})
        await x.waitForTimeout(2500)
        await haus.waitForFunction(()=>__th.furnIds().bluete===1&&__th.lobby().spieler.filter(Boolean).length===4)
        await x.waitForSelector('.gastspiel[data-aktiv="traumhaus"]')
        console.log('App-Wechsel im Gastspiel · 15 Sekunden')
      }
      if(key==='golf'){
        for(const u of [x,y]){
          const f=u.frames().find(r=>r.url().includes('/minigolf'))
          await f.waitForSelector('#steuerung:enabled',{timeout:70000})
          const rect=await f.locator('#feld').boundingBox()
          const px=rect.x+rect.width/2,py=rect.y+rect.height*.38
          await u.mouse.move(px,py);await u.mouse.down();await u.mouse.move(px,py+115,{steps:3});await u.mouse.up()
          await f.waitForSelector('#steuerung:disabled',{timeout:14000})
          console.log('Golf · Schlag')
        }
      }
    }catch(e){
      fehler++
      console.log(key,e.name,await beide(u=>u.evaluate(()=>{
        const d=document.querySelector('.gastspiel'),w=d?.querySelector('iframe')?.contentWindow
        const n=w?.NeonJump||w?.PrismaRallye||w?.NexusWacht
        return [d?.dataset.aktiv,w?.TischZahl?.(),w?.LOBBY?.spieler?.length,n?.netz?.phase,n?.netz?.leute?.length,document.querySelector('#meldung').innerText]
      })))
    }
    await lobby('Spiel '+key+Number(gast));await warten('Spiel '+key+Number(!gast))
    if(gast&&await y.locator('.gastspiel').count()){await y.waitForTimeout(1200);await y.getByText("Zurück zur Stadt",{exact:true}).first().tap({timeout:95000});console.log('Rückkehr angetippt')}
    await beide(u=>u.waitForSelector('.gastspiel',{state:'detached',timeout:95000}))
    assert.deepEqual(await stand(),vorher)
    schritt(key+' · Stand erhalten')
    await lobby('Zurück '+key+Number(gast));await warten('Zurück '+key+Number(!gast))
  }
  assert.equal(fehler,0)
  if(!gast)await ziehen(x)
  else await x.getByText('Würfeln',{exact:true}).waitFor()
  await lobby('Ende '+Number(gast));await warten('Ende '+Number(!gast))
  schritt('Stand erhalten · weiterer Zug erfolgreich')
})().catch(e=>{console.error(phase,e.name,e.message.split('\n')[0].replace(/tisch=.*/i,'').slice(0,90));process.exitCode=1}).finally(()=>browser?.close())
