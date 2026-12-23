/* Online-Lobby: Platzliste, Name ändern, Entfernen, QR-Einladung.
 * Fixture im echten Spielcode, KEIN echtes Netz: Verbindungen sind Attrappen, die Gesendetes festhalten.
 * Aufruf: LP_BASE=http://127.0.0.1:8201 LP_OUT=/tmp/lp-lobby node spiele-dev/lebenspfad/lobby-qa.cjs */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const base=process.env.LP_BASE||'http://127.0.0.1:8201',out=process.env.LP_OUT||'/tmp/lp-lobby';
function fixture(){
 const api=window.__lobby={};
 let alle=[]; // netKick nimmt die Verbindung sofort aus NET.conns, der Test liest sie danach noch
 function conn(idx){const c={_idx:idx,open:true,sent:[],closed:false,send(d){this.sent.push(JSON.parse(d));},close(){this.closed=true;}};return c;}
 api.host=()=>{NET.on=true;NET.host=true;NET.my=0;NET.started=false;NET.code='ABCD';NET.names=['Anna','Ben'];NET.cfgs=[loadChar(0),loadChar(1)];NET.ready=[true,false];NET.bots=[];
  NET.conns=[conn(1)];alle=NET.conns.slice();netLobbyShow();netPlayersUpd();return true;};
 api.guest=()=>{NET.on=true;NET.host=false;NET.my=1;NET.started=false;NET.code='ABCD';NET.names=['Anna','Ben'];NET.cfgs=[loadChar(0),loadChar(1)];NET.ready=[true,false];
  NET.conns=[conn(null)];alle=NET.conns.slice();netLobbyShow();netPlayersUpd();return true;};
 api.state=()=>({names:NET.names.slice(),ready:(NET.ready||[]).slice(),sent:alle.map(c=>c.sent),closed:alle.map(c=>c.closed),on:NET.on});
 api.hostRename=(i,n)=>netHostRename(i,n);
 api.kick=i=>netKick(i);
 api.started=v=>{NET.started=v;netPlayersUpd();};
 api.msg=m=>netOnMsg(m);
 api.url=()=>netInviteUrl();
 api.qrPixels=()=>{const cv=document.getElementById('netQr'),d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data;let dark=0;for(let i=0;i<d.length;i+=4)if(d[i]<60)dark++;return {w:cv.width,h:cv.height,dark,total:d.length/4};};
}
(async()=>{fs.mkdirSync(out,{recursive:true});const checks=[],errors=[];const ok=(name,cond,data)=>{checks.push(name);assert(cond,name+' '+JSON.stringify(data||''));};
 const b=await chromium.launch({executablePath:process.env.LP_CHROME||undefined,args:['--no-sandbox','--use-gl=swiftshader','--enable-unsafe-swiftshader']});
 try{for(const profile of [{name:'desktop',viewport:{width:1280,height:900}},{name:'handy',viewport:{width:390,height:844},isMobile:true,hasTouch:true}]){
   const ctx=await b.newContext({viewport:profile.viewport,isMobile:!!profile.isMobile,hasTouch:!!profile.hasTouch}),p=await ctx.newPage(),T=profile.name+': ';
   p.on('pageerror',e=>errors.push(e.message));
   await p.addInitScript(()=>{localStorage.setItem('lp_tut_seen','1');localStorage.setItem('lp_opt',JSON.stringify({music:false,sfx:false,motion:false,graphics:'light'}));});
   await p.route('**/lebenspfad.html',async route=>{const r=await route.fetch();const h=await r.text();const i=h.lastIndexOf('})();');assert(i>0);await route.fulfill({response:r,body:h.slice(0,i)+'('+fixture.toString()+')();'+h.slice(i)});});
   await p.goto(base+'/lebenspfad.html',{waitUntil:'domcontentloaded'});await p.waitForFunction(()=>window.__lobby);
   // --- Gastgeber ---
   await p.evaluate(()=>__lobby.host());
   const seats=p.locator('#netPlayers .net-seat');await seats.first().scrollIntoViewIfNeeded();
   ok(T+'vier Plätze, zwei frei',await seats.count()===4&&await p.locator('#netPlayers .net-seat.is-free').count()===2);
   const t0=await seats.nth(0).innerText(),t1=await seats.nth(1).innerText(),t2=await seats.nth(2).innerText();
   ok(T+'Gastgeber-Zeile nennt «Du» und Gastgeber',/Anna · Du/.test(t0)&&/Gastgeber/.test(t0),t0);
   ok(T+'Gast-Zeile zeigt Status und Entfernen',/Ben/.test(t1)&&/Wählt/.test(t1)&&await seats.nth(1).locator('.net-seat-kick').count()===1,t1);
   ok(T+'freier Platz beschriftet',/Platz 3 frei/.test(t2),t2);
   ok(T+'kein Entfernen-Knopf beim Gastgeber selbst',await seats.nth(0).locator('.net-seat-kick').count()===0);
   const over=await p.evaluate(()=>({sw:document.documentElement.scrollWidth,iw:innerWidth,rows:[...document.querySelectorAll('#netPlayers .net-seat')].map(r=>{const b=r.getBoundingClientRect();return [Math.round(b.left),Math.round(b.right)];})}));
   ok(T+'Platzliste ohne seitliches Scrollen',over.sw<=over.iw&&over.rows.every(r=>r[0]>=0&&r[1]<=over.iw),over);
   // --- QR ---
   await p.locator('#netQrBtn').click();await p.waitForFunction(()=>document.getElementById('netQrWrap').style.display==='block');
   const qr=await p.evaluate(()=>__lobby.qrPixels()),url=await p.evaluate(()=>__lobby.url());
   ok(T+'QR gezeichnet (dunkle und helle Module)',qr.w>100&&qr.dark>qr.total*.15&&qr.dark<qr.total*.7,qr);
   ok(T+'QR-Link führt in diesen Raum',/\/lebenspfad\.html\?raum=ABCD(&server=[01])?$/.test(url),url);
   await p.locator('#netLobby').screenshot({path:path.join(out,profile.name+'-lobby-host.png')});
   await p.locator('#netQrBtn').click();ok(T+'QR schliesst wieder',await p.evaluate(()=>document.getElementById('netQrWrap').style.display==='none'));
   // --- Name ändern (Gastgeber über die Oberfläche) ---
   await p.locator('#netRenameBtn').click();ok(T+'Namensfeld vorbefüllt',await p.locator('#netRenameIn').inputValue()==='Anna');
   await p.locator('#netRenameIn').fill('Ben');await p.locator('#netRenameOk').click();
   let st=await p.evaluate(()=>__lobby.state());ok(T+'doppelter Name wird eindeutig',st.names[0]==='Ben 2'&&st.names[1]==='Ben',st.names);
   await p.locator('#netRenameBtn').click();await p.locator('#netRenameIn').fill('  <b>Zoé</b> ');await p.locator('#netRenameIn').press('Enter');
   st=await p.evaluate(()=>__lobby.state());ok(T+'Name bereinigt, Enter speichert',st.names[0]==='bZoé/b',st.names);
   // --- Gast benennt sich um (Host-Seite) ---
   ok(T+'Host übernimmt Gast-Namen',await p.evaluate(()=>__lobby.hostRename(1,'Carla'))===true&&(await p.evaluate(()=>__lobby.state())).names[1]==='Carla');
   ok(T+'leerer Name und Robo-Name abgelehnt',await p.evaluate(()=>__lobby.hostRename(1,'   '))===false&&await p.evaluate(()=>__lobby.hostRename(1,'Robo 🤖'))===false);
   ok(T+'fremder Platz ausserhalb der Liste abgelehnt',await p.evaluate(()=>__lobby.hostRename(3,'X'))===false);
   // --- Entfernen ---
   await p.evaluate(()=>__lobby.started(true));
   ok(T+'im laufenden Spiel kein Entfernen und kein Umbenennen',await seats.nth(1).locator('.net-seat-kick').count()===0&&await p.evaluate(()=>__lobby.kick(1))===false&&await p.evaluate(()=>__lobby.hostRename(1,'Dora'))===false);
   await p.evaluate(()=>__lobby.started(false));
   ok(T+'Gastgeber kann sich nicht selbst entfernen',await p.evaluate(()=>__lobby.kick(0))===false);
   await seats.nth(1).locator('.net-seat-kick').click();await p.waitForTimeout(350);
   st=await p.evaluate(()=>__lobby.state());ok(T+'Entfernen sendet «kick» und schliesst die Verbindung',st.sent[0].some(m=>m.t==='kick')&&st.closed[0]===true&&st.names.length===1,st);
   // --- Gast ---
   await p.evaluate(()=>__lobby.guest());
   ok(T+'Gast sieht «Du» am eigenen Platz und keinen Entfernen-Knopf',/Ben · Du/.test(await seats.nth(1).innerText())&&await p.locator('.net-seat-kick').count()===0);
   await p.locator('#netRenameBtn').click();await p.locator('#netRenameIn').fill('Benno');await p.locator('#netRenameOk').click();
   st=await p.evaluate(()=>__lobby.state());ok(T+'Gast schickt «rename» an den Gastgeber, ändert die Liste nicht selbst',st.sent[0].some(m=>m.t==='rename'&&m.n==='Benno')&&st.names[1]==='Ben',st);
   await p.locator('#netLobby').screenshot({path:path.join(out,profile.name+'-lobby-gast.png')});
   await p.evaluate(()=>__lobby.msg({t:'kick'}));
   ok(T+'entfernter Gast landet wieder im Raum-Menü mit Hinweis',await p.evaluate(()=>document.getElementById('netLobby').style.display==='none'&&!__lobby.state().on)&&/entfernt/.test(await p.evaluate(()=>document.body.innerText)));
   await ctx.close();}
  assert.deepEqual(errors,[]);console.log(checks.length+' Prüfungen ok');
 }catch(e){console.error(String(e.stack||e).slice(0,900));console.error('bestanden bis dahin: '+checks.length);process.exitCode=1;}finally{await b.close();}
})();
