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
    await c.route('**/js/city-empire/spiel.mjs?*',async r=>{const response=await r.fetch(),zeilen=(await response.text()).match(/[^\n]*\n|[^\n]+$/g);for(const [i,n,x] of [[435, 1, ["   if(m.art==='vorschlag'&&!ausflug&&m.id===s.id&&!fenster.open&&Object.hasOwn(zieleTisch,m.key)){auswahlTisch(m.key);return}\n"]], [356, 0, ["window.addEventListener('message',e=>{\n", " if(ausflug&&e.source===ausflug.dialog.querySelector('iframe').contentWindow&&['mini-back','nochmal'].includes(e.data))ausflug.dialog.querySelector('button').click()\n", "})\n"]], [354, 1, [" r.frist=setTimeout(fehler,110000)\n"]], [349, 3, [" function pruefen(fertig){\n", "  try{laden(fertig)}catch(e){console.error(e);fehler()}\n", " }\n", " frame.onload=()=>pruefen(true)\n", " r.pruefen=setInterval(()=>pruefen(false),150)\n", " frame.src='/'+pfad+'?duo=1'\n"]], [340, 8, ["  r.status('connected')\n", "  r.pruefen=setInterval(abgleich,180)\n", "  if(!platz)verteilen()\n"]], [336, 3, ["    info.textContent=titel+' \u00b7 '+zahl\n", "    d.dataset.aktiv=key\n", "    clearInterval(r.pruefen);clearTimeout(r.frist)\n", "   }\n", "  }\n", "  r.post=m=>{for(const fn of empfang)fn(m)}\n", "  r.empfang=m=>{\n", "   const i=sitze.indexOf(m._von)\n", "   if(i>0)r.post({...m,_von:i})\n", "  }\n", "  w.document.addEventListener('click',e=>{\n", "   if(e.target.closest?.('a[href]')){e.preventDefault();e.stopImmediatePropagation();zurueck.click()}\n", "  },true)\n", "  if(N)w.MP.host=w.MP.mehrHost=w.MP.joinMehr=()=>kanal\n", "  if(N){\n", "   N.steht=false\n", "   if(!N.P.aktiv())(N.P.neu||N.P.anlegen).call(N.P,name.slice(0,14),platz%4)\n", "   if(platz)N.netz.betrete(netz.code)\n", "   else N.netz.oeffne()\n", "  }else w.KoopStart(kanal)\n"]], [323, 12, ["  function abgleich(){\n", "   if(ausflug!==r)return\n", "   if(N&&!platz&&N.netz.phase==='lobby'&&N.netz.leute.length===namen.length)N.netz.los()\n", "   const zahl=N?N.netz.aktiv()?namen.length:0:w.TischZahl?.()||0\n", "   if(zahl===namen.length){\n", "    if(N)N.steht=false\n"]], [320, 0, ["    if(args.length)args[0]=sitze[args[0]]\n"]], [312, 4, ["   namen,platz,gaeste:()=>netz.gaeste().map(k=>sitze.indexOf(k)).filter(i=>i>0),\n", "   onMessage:fn=>empfang.push(fn),onStatus:fn=>status.push(fn),close:()=>{}}\n", "  r.status=st=>{kanal.status=st;for(const fn of status)fn(st)}\n"]], [309, 2, ["  const empfang=[],status=[]\n", "  // Die Spielpl\u00e4tze sind fortlaufend, die Verbindungsnummern k\u00f6nnen L\u00fccken haben.\n"]], [301, 5, ["  const w=frame.contentWindow,N=w[global]\n", "  if(global?(!N?.netz||!w.MP):!w.KoopStart){\n", "   if(fertig)fehler()\n"]], [298, 1, [" frame.title=titel\n", " frame.style.visibility='hidden'\n", " function fehler(){\n", "  if(ausflug!==r)return\n", "  if(platz)netz.send({art:'zurueck',id})\n", "  zurStadt();meldung(titel+' konnte nicht starten. Eure Partie bleibt erhalten.')\n", " }\n"]], [294, 2, [" const leiste=el('div','','zeile'),info=text(titel+' l\u00e4dt \u2026')\n"]], [289, 0, [" const r=ausflug={id,dialog:d,bereit:false}\n"]], [288, 0, [" const [titel,pfad,global]=zieleTisch[key]\n", " const sitze=s.sitze.filter(Number.isInteger),namen=sitze.map((_,i)=>s.leute[i].name)\n"]], [285, 1, [" if(ausflug?.id===id||typeof id!=='string')return\n", " const key=id.split(':')[0]\n", " if(!Object.hasOwn(zieleTisch,key))return\n"]], [271, 2, ["   else gastspiel(key+':'+crypto.randomUUID())\n", "  },key===vorschlag)\n", "  b.dataset.ziel=key;liste.append(b)\n", " }\n", " dialog(platz?'Spiel vorschlagen':'Spiel wechseln',text(vorschlag?'Vorschlag \u00b7 '+zieleTisch[vorschlag][0]:'Eure Stadt pausiert f\u00fcr alle.'),liste,taste('Weiterspielen',()=>fenster.close()))\n"]], [269, 1, ["   if(platz){netz.send({art:'vorschlag',id:s.id,key});meldung('Vorschlag gesendet')}\n"]], [265, 3, [" if(anzahl>4)return dialog('Spiel wechseln',text('Ein gemeinsamer Wechsel ist f\u00fcr zwei bis vier Personen m\u00f6glich.'),taste('Weiter',()=>fenster.close(),true))\n", " const liste=el('div','','tischwahl')\n", " for(const [key,[titel]] of Object.entries(zieleTisch)){\n", "  const b=taste(titel,()=>{\n"]], [263, 1, ["const zieleTisch={\n", " jump:['Neon Jump','neon-jump-kampagne','NeonJump'],\n", " rallye:['Prisma Rallye','prisma-rallye','PrismaRallye'],\n", " wacht:['Nexus-Wacht','nexus-wacht','NexusWacht'],\n", " rift:['Rift Rush','rift-rush'],\n", " versteck:['Versteck dich 3D','versteck'],\n", " lebenspfad:['Lebenspfad','lebenspfad'],\n", " traumhaus:['Traumhaus','traumhaus'],\n", " golf:['Alpengolf','minigolf']\n", "}\n", "function auswahlTisch(vorschlag){\n"]]])zeilen.splice(i,n,...x);await r.fulfill({response,body:zeilen.join('')})})
    await c.route('**/assets/city-empire/spiel.css?*',async r=>{const response=await r.fetch(),zeilen=(await response.text()).match(/[^\n]*\n|[^\n]+$/g);for(const [i,n,x] of [[105, 0, [".tischwahl{display:grid;grid-template-columns:1fr 1fr;gap:8px}\n", ".tischwahl button{padding:8px 4px;min-height:56px;line-height:1.2;font-size:15px}\n", ".gastspiel .zeile button{flex-shrink:0}\n"]]])zeilen.splice(i,n,...x);await r.fulfill({response,body:zeilen.join('')})})
    await c.route('**/js/minigolf/spiel.mjs?*',async r=>{const response=await r.fetch(),zeilen=(await response.text()).match(/[^\n]*\n|[^\n]+$/g);for(const [i,n,x] of [[883, 0, [" if(s.namen){\n", "  raum=s;platz=s.platz;\n", "  start(s.namen);anzeigen();\n", "  const bereit=new Set([0]);\n", "  window.TischZahl=()=>platz? (verbunden?stand.balls.length:0):bereit.size;\n", "  function abgleich(){if(!platz)sync();else s.send({art:'holen'})}\n", "  s.onMessage(m=>{\n", "   if(platz&&m.art==='stand'){uebernehmen(m);return}\n", "   if(!platz&&m.art==='holen'){bereit.add(m._von);sync();return}\n", "   if(ende()||ball||m.folge!==folge||!passt(m.a))return;\n", "   if(!platz&&m._von!==stand.wer)return;\n", "   if(m.art==='ziel'&&stand.wer!==platz){\n", "    aim=m.a;aufzug=m.zug===1?1:0;linie();\n", "    if(!platz)s.sendFastAusser(m._von,m);\n", "   }\n", "   if(!platz&&m.art==='wunsch')starten(m.a);\n", "   if(platz&&m.art==='los')rollen(m.a);\n", "  });\n", "  s.onStatus(st=>{verbunden=st==='connected';if(verbunden)abgleich();else unterbrechen();hud()});\n", "  setInterval(()=>{if(verbunden&&wartet)abgleich()},3500);\n", "  document.addEventListener('visibilitychange',()=>{if(!document.hidden)abgleich()});\n", "  return;\n", " }\n"]], [870, 1, [" if(!Number.isSafeInteger(r)||r<serie||(r===serie&&(parallel()||m.folge<folge))||!m.stand||!kurs[m.stand.nr]||!Array.isArray(m.stand.balls)||m.stand.balls.length!==(raum?.namen?.length||2)||!passt(m.aim)||!Array.isArray(m.punkte)||!Array.isArray(m.namen))return;\n"]], [768, 1, [" if(raum&&platz>0){wartet=true;hud();raum.send({art:'wunsch',folge,a:aim});return}\n"]], [712, 1, [" if(raum&&!raum.namen&&verbunden&&stand.wer!==platz&&!parallel()&&!ende()&&bild.zuschauen){\n"]], [598, 1, [" ball=null;spur=[];if(!parallel())folge++;wartet=platz>0&&!parallel();\n"]], [528, 1, [" const wahl=raum&&!raum.namen&&platz===0&&bahnen===tour&&!stand.nr&&!ball&&!dran().zahl;\n"]], [465, 1, ["  if(fertig){if(raum?.namen){serie++;start(namen,bahnen);sync()}else if(einzel.includes(bahnen))parkStart(einzel.indexOf(bahnen));else if(parallel()){serie++;start(namen,bahnen);sync()}else if(raum)parent.postMessage('nochmal',location.origin);else start(namen,bahnen)}\n"]], [449, 1, [" if(!raum||platz===0&&!raum.namen){\n"]], [133, 1, [" $('parkMenue').hidden=!!raum?.namen||platz===1||!aktiv;\n"]]])zeilen.splice(i,n,...x);await r.fulfill({response,body:zeilen.join('')})})
    await c.route('**/js/versteck/start.mjs?*',async r=>{const response=await r.fetch(),zeilen=(await response.text()).match(/[^\n]*\n|[^\n]+$/g);for(const [i,n,x] of [[1999, 1, ["      if (duo && !kanal?.namen && da.length > 1) liste.push(knopf(\"Minispiele\",()=>parent.KoopRaum.auswahl(true)));\n"]], [872, 1, ["  w.onMessage(m=>{\n", "    const von=host?(w.namen?\"gast\"+m._von:\"gast\"):\"host\";\n", "    if(host&&w.namen&&m.t===\"__weg\")return abgang(von);\n", "    empfang(von,m);\n", "  });\n"]], [866, 1, ["  id = host ? \"host\" : w.namen ? \"gast\"+w.platz : \"gast\";\n", "  if(w.namen)window.TischZahl=()=>s?.spieler.filter(p=>p.dabei).length||0;\n"]]])zeilen.splice(i,n,...x);await r.fulfill({response,body:zeilen.join('')})})
    await c.route('**/lebenspfad?*',async r=>{const response=await r.fetch(),zeilen=(await response.text()).match(/[^\n]*\n|[^\n]+$/g);for(const [i,n,x] of [[3710, 0, ["  if(s.namen){\n", "    NET.host=s.role===\"host\";NET.my=s.platz;NET.code=s.code;\n", "    NET.names=s.namen.map(n=>n.slice(0,12));NET.ready=NET.names.map(()=>false);\n", "    NET.cfgs=[];NET.cfgs[0]=loadChar(0);NET.ready[0]=true;\n", "    NET.conns=NET.host?NET.names.slice(1).map((_,j)=>({\n", "      open:true,_idx:j+1,send:t=>s.sendAn(j+1,JSON.parse(t)),close:()=>{}\n", "    })):[{open:true,send:t=>s.send(JSON.parse(t)),close:()=>{}}];\n", "    window.TischZahl=()=>NET.started?NET.names.length:0;\n", "    s.onStatus(st=>{\n", "      if(!NET.host&&st===\"connected\")s.send({t:\"beitritt\",cfg:loadChar(0)});\n", "    });\n", "    s.onMessage(m=>{\n", "      if(!NET.host){netApply(m);return;}\n", "      const i=m._von,c=NET.conns[i-1];\n", "      if(!c)return;\n", "      if(m.t===\"beitritt\"){\n", "        if(NET.started){netSyncTo(c);netBroadcastPres();return;}\n", "        NET.cfgs[i]=sanCfg(m.cfg)||loadChar(i);NET.ready[i]=true;\n", "        if(NET.ready.every(Boolean))netLaunch();\n", "        return;\n", "      }\n", "      if(!NET.started)return;\n", "      if(m.t===\"resync\"){netSyncTo(c);return;}\n", "      if(![\"roll\",\"pick\",\"chat\",\"emo\",\"meetact\"].includes(m.t))return;\n", "      if((m.t===\"roll\"||m.t===\"pick\")&&G&&G.turn!==i)return;\n", "      m.i=i;netOnMsg(m,c);\n", "    });\n", "    return;\n", "  }\n"]]])zeilen.splice(i,n,...x);await r.fulfill({response,body:zeilen.join('')})})
    await c.route('**/rift-rush?*',async r=>{const response=await r.fetch(),zeilen=(await response.text()).match(/[^\n]*\n|[^\n]+$/g);for(const [i,n,x] of [[117, 0, ["<script>\n", "// Am Stadttisch liefert die bestehende Verbindung jedem Gast seine Platznummer.\n", "window.KoopStart=s=>{\n", "  const ich=s.platz,anzahl=s.namen.length;\n", "  playerNames[0]=Profiles.clean(s.namen[ich].slice(0,14))||('Spieler '+(ich+1));\n", "  let gestartet=false;\n", "  window.TischZahl=()=>gestartet?anzahl:0;\n", "  RoomLink.connect=(_,h)=>{\n", "    queueMicrotask(()=>{\n", "      h.open('TISCHX',ich);\n", "      if(!ich)for(let k=1;k<anzahl;k++)h.join(k);\n", "    });\n", "    const da=new Set();\n", "    s.onMessage(m=>{\n", "      const k=ich?0:m._von;\n", "      if(m.t==='__weg')return;\n", "      if(!ich&&m.t==='hello')da.add(k);\n", "      h.message(k,m);\n", "      if(ich&&m.t==='lobby'&&m.players.length===anzahl&&!m.players.find(p=>p.id===ich)?.ready&&!gestartet)Room.action('roomReady');\n", "      if(!ich&&m.t==='ready'&&m.ready&&!gestartet)Room.action('roomStart');\n", "      if(ich&&m.t==='start')gestartet=true;\n", "    });\n", "    return {send(k,m){\n", "      if(m.t==='start')gestartet=true;\n", "      if(ich)s.send(m);\n", "      else if(k)s.sendAn(k,m);\n", "      else for(const i of da)s.sendAn(i,m);\n", "    },close(){},kick(){}};\n", "  };\n", "  Room.open(ich?'TISCHX':'');\n", "};\n", "</script>\n"]]])zeilen.splice(i,n,...x);await r.fulfill({response,body:zeilen.join('')})})
    await c.route('**/traumhaus?*',async r=>{const response=await r.fetch(),zeilen=(await response.text()).match(/[^\n]*\n|[^\n]+$/g);for(const [i,n,x] of [[21421, 0, ["// Der Metropole-Tisch hat bereits verbundene, nummerierte Pl\u00e4tze.\n", "window.KoopStart=function(kanal){\n", "  if(!kanal.namen)return;\n", "  document.getElementById(\"mpName\").value=kanal.namen[kanal.platz].slice(0,12);\n", "  MP.host=MP.mehrHost=MP.joinMehr=()=>kanal;\n", "  if(kanal.platz)beitreten(kanal.code);\n", "  else document.getElementById(\"hostBtn\").click();\n", "  window.TischZahl=function(){\n", "    var n=LOBBY.spieler.filter(Boolean).length;\n", "    if(mpHost&&!LOBBY.gestartet&&n===kanal.namen.length)lobbyStarten();\n", "    return LOBBY.gestartet?n:0;\n", "  };\n", "};\n"]]])zeilen.splice(i,n,...x);await r.fulfill({response,body:zeilen.join('')})})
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
  for(const key of ["lebenspfad", "traumhaus", "golf"]){
    schritt('Start '+key)
    if(!gast){
      await x.tap('#wechsel');await tap(x,'Spiel wechseln');await x.tap('[data-ziel="'+key+'"]')
    }
    try{
      await beide(u=>u.waitForSelector('.gastspiel[data-aktiv="'+key+'"]',{timeout:65000}))
      schritt(key+' · 4 Spieler')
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
    if(gast&&await y.locator('.gastspiel').count()){await y.waitForTimeout(1200);await tap(y,'Zurück zur Stadt')}
    await beide(u=>u.waitForSelector('.gastspiel',{state:'detached',timeout:28000}))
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
