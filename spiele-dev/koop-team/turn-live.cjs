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
  schritt('Chat empfangen, Mikrofon starten');
  await p.tap('#mikro');
  async function messen(){
    return p.evaluate(async()=>{
      let ton=0,daten=0;
      for(const pc of window.verbindungen){
        if(pc.connectionState!=='connected')continue;
        const stats=await pc.getStats();
        for(const s of stats.values()){
          if(s.type==='transport'&&s.selectedCandidatePairId){
            const pair=stats.get(s.selectedCandidatePairId);
            if(stats.get(pair.localCandidateId)?.candidateType!=='relay'||stats.get(pair.remoteCandidateId)?.candidateType!=='relay')throw Error('Direkter Weg');
            if(pair.bytesReceived>0&&pair.bytesSent>0)daten++;
          }
          if(s.type==='inbound-rtp'&&s.kind==='audio')ton+=s.totalAudioEnergy||0;
        }
      }
      return {ton,daten};
    });
  }
  async function tonprobe(){
    const vorher=await messen();
    for(let i=0;i<25;i++){
      await p.waitForTimeout(1000);
      const jetzt=await messen();
      if(jetzt.daten>=2&&jetzt.ton>vorher.ton){console.log('Relay für Daten und frischen Ton bestätigt');return}
    }
    throw Error('Tonprobe');
  }
  await tonprobe();
  await lobby('Ton bereit '+Number(gast));await warten('Ton bereit '+Number(!gast));
  schritt('Metropole eröffnen');
  if(!gast){await p.tap('#pick');await p.tap('[data-game=cityempire]')}
  const spiel=async key=>{
    await p.waitForFunction(k=>KoopRaum.spiel===k,key);
    return p.frameLocator('iframe[src*="duo=1"]').first();
  };
  const f=await spiel('cityempire');
  if(!gast){
    await f.locator('#wechsel').tap();
    await f.getByText('Neue Partie',{exact:true}).tap();
    await f.getByRole('combobox',{name:'Karte'}).selectOption('1');
    await f.getByText('Stadt eröffnen').tap();
  }
  const gross=async()=>f.locator('canvas[aria-label*="24 Feldern"]').waitFor();
  await gross();
  const zug=async()=>{
    await f.getByText('Würfeln',{exact:true}).tap();
    const kaufen=f.locator('#aktionen button').filter({hasText:/^Kaufen/});
    const ende=f.getByText('Zug beenden',{exact:true});
    await kaufen.or(ende).first().waitFor();
    if(await kaufen.count())await kaufen.first().tap();
    await ende.tap();
  };
  schritt('Zug Gastgeber');
  if(!gast)await zug();
  else await f.getByText('Würfeln',{exact:true}).waitFor();
  schritt('App-Wechsel simulieren');
  if(gast){
    const tab=await ctx.newCDPSession(p);
    await p.evaluate(()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))});
    await ctx.setOffline(true);
    await tab.send('Page.setWebLifecycleState',{state:'frozen'});
    await p.waitForTimeout(20000);
    await tab.send('Page.setWebLifecycleState',{state:'active'});
    await ctx.setOffline(false);
    await p.evaluate(()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))});
    await p.waitForTimeout(2000);
    schritt('Zug Gast');
    await zug();
  }
  await f.locator('#daten').filter({hasText:'Runde 2 / 30'}).waitFor({timeout:95000});
  const stand=async()=>Promise.all(['#daten','#leiste'].map(id=>f.locator(id).innerText()));
  const vorher=await stand();
  schritt('Runde 2 · Rückkehr bestätigt');
  const wechsel=async(key,ich)=>{
    if(ich){
      await p.evaluate(()=>KoopRaum.auswahl());
      await p.locator('[data-game='+key+']:visible').first().tap();
    }else await p.getByText('Gemeinsam wechseln',{exact:true}).tap();
    await spiel(key);
    await p.waitForTimeout(3000);
  };
  await wechsel('kritzelblitz',!gast);
  schritt('Kritzelblitz · Gast schlägt Metropole vor');
  await wechsel('cityempire',gast);
  console.log('Wieder im Spiel',await f.locator('#daten').innerText());
  await gross();
  assert.deepEqual(await stand(),vorher);
  await tonprobe();
  await p.waitForTimeout(4000);
  schritt('Erfolgreich');
})().catch(e=>{console.error(phase,e.name,e.message.split('\n')[0].slice(0,100));process.exitCode=1}).finally(()=>browser?.close());
