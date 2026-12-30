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
  const ctx=await browser.newContext({userAgent:'Mozilla/5.0 (Linux; Android 14) Chrome/140 Mobile AbanSpiele/1',viewport:{width:gast?360:390,height:800},hasTouch:true,isMobile:true,locale:'de-CH',serviceWorkers:'block'});
  const fs=require('node:fs');
  await ctx.route('https://abannews.com/**',async r=>{
    const url=new URL(r.request().url());
    if(/^\/(api|cdn-cgi)\//.test(url.pathname))return r.continue();
    let path=decodeURIComponent(url.pathname).slice(1);
    if(!path.split('/').pop().includes('.'))path+='.html';
    if(path==='app.js')path='spiele-dev/android-probe/app.js';
    if(!/^[a-zA-Z0-9_.\/-]+$/.test(path)||path.includes('..')||!fs.existsSync(path))return r.fulfill({status:404,body:''});
    if(path.endsWith('.html'))return r.fulfill({body:fs.readFileSync(path,'utf8').replace('<head>','<head><script src="/app.js"></script>'),contentType:'text/html'});
    return r.fulfill({path,...(/\.m?js$/.test(path)?{contentType:'application/javascript'}:{})});
  });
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
  p.on("response",r=>{if(r.url().endsWith("/api/umleitung"))console.log("App TURN HTTP",r.status())});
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
  schritt('Neon Racer');
  if(!gast){await p.tap('#pick');await p.tap('[data-game=racer]')}
  await p.waitForFunction(()=>KoopRaum.spiel==='racer');
  await p.waitForTimeout(3000);
  schritt('Wechsel zu Neon Jump');
  if(!gast){await p.tap('#fold');await p.tap('#duoWechsel');await p.tap('[data-game=sprung]')}
  else await p.getByText('Gemeinsam wechseln',{exact:true}).tap();
  await p.waitForFunction(()=>KoopRaum.spiel==='sprung');
  const senden=async t=>{await p.tap('#duoText');await p.fill('#duoInput',t);await p.tap('#duoSenden');await p.tap('#duoZu')};
  const lesen=async t=>{await p.tap('#duoText');await p.locator('#duoLog').getByText(t).first().waitFor({timeout:90000});await p.tap('#duoZu')};
  schritt('App-Wechsel simulieren');
  if(gast){
    const tab=await ctx.newCDPSession(p);
    await p.evaluate(()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))});
    await ctx.setOffline(true);
    await tab.send('Page.setWebLifecycleState',{state:'frozen'});
    await p.waitForTimeout(35000);
    await tab.send('Page.setWebLifecycleState',{state:'active'});
    await ctx.setOffline(false);
    await p.evaluate(()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))});
    await senden('Zurück');await lesen('Willkommen');
  }else{await lesen('Zurück');await senden('Willkommen')}
  schritt('Ton nach Rückkehr');
  await tonprobe();
  await senden('Fertig '+Number(gast));await lesen('Fertig '+Number(!gast));
  await p.waitForTimeout(2000);
  schritt('Erfolgreich');
})().catch(e=>{console.error(phase,e.name);process.exitCode=1}).finally(()=>browser?.close());
