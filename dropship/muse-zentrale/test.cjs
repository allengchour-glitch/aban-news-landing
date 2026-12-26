const {chromium}=require('playwright');const fs=require('fs');
const HTML=fs.readFileSync(__dirname+'/index.html','utf8').replace('__ORDNER__','ORDNERTEST').replace('__AUFGABE__','trig_test');
const bilder=process.argv.includes('bilder');
// Nachgestellte Umgebung: gleiche Antwortformen wie der echte Google-Drive-Anschluss
const attrappe=(o)=>{
  const DOC='application/vnd.google-apps.document',MD='text/markdown';const t=(m)=>new Date(Date.now()-m*6e4).toISOString();
  const F=[
   {id:'c1',title:'CLAUDE_2026-12-26_1850_drei-fragen',mimeType:DOC,createdTime:t(4),text:'Drei Entscheide\n\n  \n\nFRAGE AN INHABER: Soll Muse im Autopilot den Kanal «Meta Ads» pausieren? Er darf sonst bis zu CHF 28.12 pro Tag ausgeben.\n\nFRAGE AN INHABER: Darf Muse das Titelbild im Kanal «Shop» nach dem Entwurf ändern?\n\nDanke\\!'},
   {id:'c2',title:'CLAUDE_2026-12-26_1830_naechste-aufgaben',mimeType:DOC,createdTime:t(30),text:'NÄCHSTE AUFGABEN\n\n1\\) Google\\-Indexierung\n\nhttps://luxestyle.ch/collections/selbst-gestalten-1'},
   {id:'m1',title:'MUSE_2026-12-26_1646_google-indexierung-nicht-ausgefuehrt.md',mimeType:MD,createdTime:t(120),text:'\\# Postfach-Antwort: Google-Indexierung  \n  \nDatum/Zeit: 2026-12-26 16:46 CET  \nBezug: CLAUDE\\_2026-12-26\\_1700\\_google-indexierung-10-seiten  \n  \n\\#\\# Status: NICHT ausgeführt  \n  \n\\- Keine Indexierung beantragt.  \n\\- <img src=x onerror="window.BOESE=1"> **fett**  \n'},
   {id:'c3',title:'CLAUDE_2026-12-26_1700_google-indexierung-10-seiten',mimeType:DOC,createdTime:t(143),text:'AUFTRAG: 10 Seiten bei Google'},
   {id:'v1',title:'2026-12-26_fitness-armband_v2.mp4',mimeType:'video/mp4',createdTime:t(300),viewUrl:'https://drive.google.com/file/d/v1/view'},
   {id:'x1',title:'MUSE_2026-12-25_1200_<img src=x onerror=window.BOESE=1>.md',mimeType:MD,createdTime:t(1500),text:'Frage frueher\n\\*\\*FRAGE AN DEN INHABER:\\*\\* Alte Frage, schon beantwortet?'},
   {id:'i1',title:'INHABER_2026-12-25_1300_ja_frage1_zu_MUSE_2026-12-25_1200_<img src=x onerror=window.BOESE=1>',mimeType:DOC,createdTime:t(1400),text:'ANTWORT DES INHABERS: JA'},
   {id:'p1',title:'layout-entwurf-a3.png',mimeType:'image/png',createdTime:t(1600),viewUrl:'javascript:alert(1)'},
   {id:'d1',title:'CLAUDE_2026-12-24_0900_dauerauftrag_woechentlich_konkurrenzpreise',mimeType:DOC,createdTime:t(3500),text:'Vorschlag\n\nFRAGE AN INHABER: Soll Muse jede Woche die Preise vergleichen?'},
   {id:'d2',title:'INHABER_2026-12-24_1000_ja_frage1_zu_CLAUDE_2026-12-24_0900_dauerauftrag_woechentlich_konkurrenzpreise',mimeType:DOC,createdTime:t(3400),text:'JA'},
   {id:'d3',title:'INHABER_2026-12-23_1000_dauerauftrag_taeglich_werbezahlen',mimeType:DOC,createdTime:t(4400),text:'x'},
   {id:'d4',title:'INHABER_2026-12-23_1200_stopp_zu_INHABER_2026-12-23_1000_dauerauftrag_taeglich_werbezahlen',mimeType:DOC,createdTime:t(4300),text:'x'},
   {id:'d5',title:'CLAUDE_2026-12-22_0900_dauerauftrag_taeglich_ohne-ja',mimeType:DOC,createdTime:t(5800),text:'ohne Frage'},
   {id:'r1',title:'POSTFACH – Regeln Version 2',mimeType:DOC,createdTime:t(1700),text:'FRAGE AN INHABER: Beispiel, keine echte Frage?'}];
  const ALT=[{id:'a1',title:'MUSE_2026-12-20_1200_alter-bericht.md',mimeType:MD,createdTime:t(9000),text:'alt'}];
  const LOG=window.LOG=[];let zaehler={};const pause=ms=>new Promise(r=>setTimeout(r,ms));
  const roh=f=>{const{text,...r}=f;return{viewUrl:'https://drive.google.com/file/d/'+f.id+'/view',modifiedTime:f.createdTime,parentId:'ORDNERTEST',...r}};
  const fehler=(code,m)=>Object.assign(new Error(m||code),{code});
  const mcp={async callTool(s,tool,i,opt){
    LOG.push([s,tool,i]);zaehler[tool]=(zaehler[tool]||0)+1;await pause(25);
    const w=(o.fehler||{})[tool];if(w){const c=typeof w==='string'?w:w[zaehler[tool]-1];if(c)throw fehler(c)}
    if(s==='Claude Code Remote'){return{content:[],payload:{}}}
    if(tool==='search_files'){
      if(i.pageToken)return{content:[],payload:{files:ALT.map(roh)}};
      let l=F;const ti=i.query.match(/title = '(.+)'$/);if(ti)l=F.filter(f=>f.title===ti[1]);else if(/dauerauftrag/.test(i.query))l=F.filter(f=>/dauerauftrag|stopp/.test(f.title));else if(/fullText/.test(i.query))l=F.filter(f=>/FRAGE AN/.test(f.text||''));
      const p=l.length?{files:l.map(roh)}:{};if(!ti&&!/fullText|dauerauftrag/.test(i.query))p.nextPageToken='SEITE2';return{content:[],payload:p}}
    if(tool==='read_file_content'){const f=[...F,...ALT].find(f=>f.id===i.fileId);return{content:[],payload:{fileContent:f.text,title:f.title}}}
    if(tool==='create_file'){const f={id:'neu'+F.length,title:i.title,mimeType:DOC,createdTime:new Date().toISOString(),text:i.textContent};if(!o.verloren)F.unshift(f);if(o.antwortWeg)throw fehler('upstream_error');return{content:[],payload:roh(f)}}
    throw fehler('bad_request')}};
  const sample=async(p,x)=>{LOG.push(['sample',p,x]);await pause(20);if(o.sampleFehler)throw fehler(o.sampleFehler);return{text:'THEMA: Video Tasse mit Foto\nAUFTRAG:\nZiel: Ein kurzes Video über die Tasse, groß im Bild.\n- Shopfotos nehmen\n- Als Datei ablegen',truncated:false}};
  window.claude={use:async n=>{await pause(10);return n==='mcp'?(o.ohneMcp?null:mcp):n==='sample'?(o.ohneSample?null:sample):n==='desktop'?(o.app?{install:{state:async()=>'installed'},notification:{show:async x=>{LOG.push(['desktop','melden',x])}},permissions:{state:async()=>window.ERLAUBT?'granted':'prompt',request:async()=>{window.ERLAUBT=1;return{notifications:'granted'}}},app:{dock:{setIcon:async u=>{LOG.push(['desktop','symbol',u.length])}}}}:o.pc?{install:{state:async()=>'available',request:async()=>{LOG.push(['desktop','install',{}]);return'installed'}}}:null):null}};
  window.NEU=f=>F.unshift(f);
};
let gut=0,schlecht=0;const ok=(n,b,x='')=>{b?gut++:(schlecht++,console.log('FEHLER:',n,x))};
(async()=>{
 const b=await chromium.launch();
 const seite=async(o={},v={})=>{const c=await b.newContext({viewport:{width:390,height:844},locale:'de-CH',timezoneId:v.tz||'Europe/Zurich',colorScheme:v.dunkel?'dark':'light',isMobile:!v.pc,hasTouch:!v.pc,...(v.w?{viewport:{width:v.w,height:v.h||900}}:{})});const p=await c.newPage();p.setDefaultTimeout(4000);p.err=[];p.on('pageerror',e=>p.err.push(String(e)));p.on('console',m=>m.type()==='error'&&!/net::|fonts/.test(m.text())&&p.err.push(m.text()));await p.addInitScript(attrappe,o);await p.route('https://zentrale.test/',r=>r.fulfill({contentType:'text/html; charset=utf-8',body:HTML}));await p.goto('https://zentrale.test/');await p.waitForTimeout(700);return p};
 const log=(p,t)=>p.evaluate(t=>window.LOG.filter(x=>x[1]===t).map(x=>x[2]),t);
 await Promise.all([
 (async()=>{const p=await seite();
  ok('zwei Fragen',await p.locator('.frage').count()===2,await p.locator('.frage').count());
  ok('Fragetext',(await p.locator('.frage .was').first().innerText()).startsWith('Soll Muse im Autopilot'));
  ok('beantwortete Frage fehlt',!(await p.locator('#fragen').innerText()).includes('Alte Frage'));
  ok('Regelbeispiel zählt nicht',!(await p.locator('#fragen').innerText()).includes('Beispiel'));
  ok('Stand nennt Muse',/Muse hat zuletzt heute um \d\d:\d\d Uhr geschrieben und schaut etwa um \d\d:46 Uhr/.test(await p.locator('#stand').innerText()),await p.locator('#stand').innerText());
  ok('kein Schadcode',await p.evaluate(()=>window.BOESE===undefined&&!document.querySelector('#liste img')));
  ok('kein javascript-Link',await p.evaluate(()=>![...document.links].some(a=>!a.href.startsWith('https://'))));
  ok('beantwortet-Status',/Muse hat geantwortet/.test(await p.locator('.n.claude',{hasText:'Google indexierung 10 seiten'}).innerText()),await p.locator('.n.claude').last().innerText());
  ok('offen-Status',/noch keine Antwort/.test(await p.locator('.n.claude',{hasText:'Nächste aufgaben'}).innerText()));
  const m=p.locator('.n.muse',{hasText:'nicht ausgeführt'});await m.locator('summary').click();await p.waitForTimeout(150);const mt=await m.locator('.text').innerText();
  ok('Text entschlüsselt',mt.includes('CLAUDE_2026-12-26_1700_google')&&!mt.includes('\\')&&mt.includes('• Keine Indexierung'),mt.slice(0,200));ok('HTML als Text',mt.includes('<img src=x'));
  await p.locator('.frage').first().locator('input').fill('Bitte heute noch');await p.locator('.frage').first().getByRole('button',{name:'Ja'}).click();await p.waitForTimeout(300);
  let c=await log(p,'create_file');ok('Ja geschrieben',c.length===1&&/^INHABER_\d{4}-\d\d-\d\d_\d{4}_ja_frage1_zu_CLAUDE_2026-12-26_1850_drei-fragen$/.test(c[0].title)&&c[0].parentId==='ORDNERTEST'&&c[0].contentMimeType==='text/plain'&&c[0].textContent.includes('INHABERS: JA')&&c[0].textContent.includes('Bemerkung: Bitte heute noch'),JSON.stringify(c));
  ok('eine Frage übrig',await p.locator('.frage').count()===1);ok('Bemerkung nicht übernommen',await p.locator('.frage input').inputValue()==='');
  await p.locator('.frage').first().getByRole('button',{name:'Nein'}).click();await p.waitForTimeout(300);c=await log(p,'create_file');ok('Nein geschrieben',c.length===2&&/_nein_frage2_zu_/.test(c[1].title)&&c[1].textContent.includes('NEIN')&&!c[1].textContent.includes('Bemerkung'));
  const du=p.locator('.n.du',{hasText:'Nein: Drei fragen'});await du.locator('summary').click();await du.getByRole('button',{name:'Antwort ändern'}).click();await p.waitForTimeout(150);ok('Frage wieder offen',await p.locator('.frage').count()===1&&(await p.locator('.frage .was').innerText()).startsWith('Darf Muse das Titelbild'));await p.locator('.frage').getByRole('button',{name:'Ja'}).click();await p.waitForTimeout(300);c=await log(p,'create_file');ok('neue Antwort geschrieben',c.length===3&&/_ja_frage2_zu_/.test(c[2].title)&&await p.locator('.frage').count()===0);
  ok('Feld leer',await p.locator('#offen').evaluate(e=>e.classList.contains('leer'))&&/wartet nichts/.test(await p.locator('#fragen').innerText()));
  await p.locator('#neuladen').click();await p.waitForTimeout(500);ok('nach Neuladen weiter leer',await p.locator('.frage').count()===0);ok('kein Doppeleintrag',await p.locator('.n.du',{hasText:'Ja: Drei fragen'}).count()===2,await p.locator('.n.du').count());
  await p.locator('#auftrag').fill('mach video tasse mit foto');await p.locator('#formulieren').click();await p.waitForTimeout(250);
  ok('Entwurf da',await p.locator('#entwurf').isVisible()&&(await p.locator('#entwurf').inputValue()).startsWith('Ziel:')&&(await p.locator('#entwurf').inputValue()).includes('gross im Bild'));
  ok('noch nichts gesendet',(await log(p,'create_file')).length===3);
  await p.locator('#entwurf').fill('Ziel: geändert');await p.locator('#senden').click();await p.waitForTimeout(300);c=await log(p,'create_file');ok('Auftrag gesendet',c.length===4&&/^INHABER_[\d_-]+_video-tasse-mit-foto$/.test(c[3].title)&&c[3].textContent==='AUFTRAG VOM INHABER AN MUSE\n\nZiel: geändert\n',JSON.stringify(c[3]));
  ok('Felder leer',await p.locator('#auftrag').inputValue()===''&&!await p.locator('#entwurf').isVisible());
  await p.locator('#auftrag').fill('Über Größe & <b>Tests</b> berichten bitte sofort jetzt');await p.locator('#direkt').click();await p.waitForTimeout(300);c=await log(p,'create_file');ok('direkt gesendet',c.length===5&&/_ueber-groesse-b-tests-b-berichten$/.test(c[4].title),c[4]?.title);
  await p.locator('#direkt').click();await p.waitForTimeout(100);ok('leer wird nicht gesendet',(await log(p,'create_file')).length===5&&/leer/.test(await p.locator('#meldung').innerText()));
  ok('Dauerliste: nur bejaht und nicht gestoppt',await p.locator('.dauer').count()===1&&/Konkurrenzpreise[\s\S]*jede Woche, seit/.test(await p.locator('#dauerListe').innerText()),await p.locator('#dauerListe').innerText());
  await p.locator('#vorlagen').getByRole('button',{name:'Trends suchen'}).click();ok('Vorlage gesetzt',await p.locator('#oft').inputValue()==='woechentlich'&&(await p.locator('#auftrag').inputValue()).startsWith('Such 5 Produkte'));await p.locator('#direkt').click();await p.waitForTimeout(300);c=await log(p,'create_file');ok('Dauerauftrag gesendet',c.length===6&&/_dauerauftrag_woechentlich_such-5-produkte/.test(c[5].title)&&/WIEDERHOLEN: jede Woche/.test(c[5].textContent)&&await p.locator('.dauer').count()===2&&await p.locator('#oft').inputValue()==='',c[5]?.title);
  await p.locator('.dauer',{hasText:'Konkurrenzpreise'}).getByRole('button').click();await p.waitForTimeout(300);c=await log(p,'create_file');ok('gestoppt',c.length===7&&/_stopp_zu_CLAUDE_2026-12-24_0900_dauerauftrag_woechentlich_konkurrenzpreise$/.test(c[6].title)&&await p.locator('.dauer').count()===1);
  await p.getByRole('button',{name:'Videos und Bilder'}).click();ok('Filter Medien',await p.locator('#liste .n').count()===2);await p.locator('#chips').getByRole('button',{name:'Muse',exact:true}).click();ok('Filter Muse',await p.locator('#liste .n.claude').count()===0&&await p.locator('#liste .n.muse').count()===2,await p.locator('#liste .n').count());
  await p.locator('#mehr').click();await p.waitForTimeout(200);ok('ältere geladen',await p.locator('#liste').getByText('Alter bericht').count()===1&&!await p.locator('#mehr').isVisible());
  await p.locator('#wecken').click();await p.waitForTimeout(100);const w=await log(p,'fire_trigger');ok('Claude geweckt',w.length===1&&w[0].trigger_id==='trig_test'&&await p.locator('#wecken').isDisabled());
  ok('keine JS-Fehler A',!p.err.length,p.err)})(),
 (async()=>{const p=await seite({fehler:{search_files:['approval_required']}});ok('Zugriff fehlt: Hinweis',/darf Google Drive noch nicht nutzen/.test(await p.locator('#meldung').innerText()));await p.locator('#neuladen').click();await p.waitForTimeout(500);ok('danach geladen',await p.locator('.frage').count()===2&&!await p.locator('#meldung').isVisible());
  const q=await seite({fehler:{search_files:'needs_reauth'}});ok('abgemeldet',/abgemeldet/.test(await q.locator('#meldung').innerText()));
  const r=await seite({fehler:{search_files:'server_not_connected'}});ok('nicht verbunden',/nicht verbunden/.test(await r.locator('#meldung').innerText()));ok('keine JS-Fehler B',![...p.err,...q.err,...r.err].length,[...p.err,...q.err,...r.err])})(),
 (async()=>{const p=await seite({antwortWeg:true});await p.locator('.frage').first().getByRole('button',{name:'Ja'}).click();await p.waitForTimeout(3100);ok('unbestätigt, aber da',/gespeichert/.test(await p.locator('#meldung').innerText())&&(await log(p,'create_file')).length===1,await p.locator('#meldung').innerText())})(),
 (async()=>{const p=await seite({antwortWeg:true,verloren:true});await p.locator('.frage').first().getByRole('button',{name:'Ja'}).click();await p.waitForTimeout(3100);ok('verloren: noch einmal',/Nicht angekommen/.test(await p.locator('#meldung').innerText())&&await p.locator('.frage').count()===2&&!await p.locator('.frage button').first().isDisabled(),await p.locator('#meldung').innerText());ok('nicht doppelt geschrieben',(await log(p,'create_file')).length===1)})(),
 (async()=>{const p=await seite({ohneMcp:true,ohneSample:true});ok('ohne Drive',/Öffne die Seite in Claude/.test(await p.locator('#meldung').innerText()));ok('ohne Claude: Knopf weg',!await p.locator('#formulieren').isVisible());ok('keine JS-Fehler C',!p.err.length,p.err);
  const q=await seite({sampleFehler:'not_granted'});await q.locator('#auftrag').fill('test');await q.locator('#formulieren').click();await q.waitForTimeout(200);ok('Ausformulieren abgelehnt',!await q.locator('#formulieren').isVisible()&&await q.locator('#auftrag').inputValue()==='test');
  const r=await seite({fehler:{fire_trigger:'blocked_by_policy'}});await r.locator('#wecken').click();await r.waitForTimeout(150);ok('Wecken nicht möglich',!await r.locator('#wecken').isVisible()&&/Postfach/.test(await r.locator('#meldung').innerText()))})(),
 (async()=>{const p=await seite({pc:1},{w:1280,pc:1});ok('App-Knopf',await p.locator('#app').innerText()==='Als App installieren');await p.locator('#app').click();await p.waitForTimeout(80);ok('App installiert',(await log(p,'install')).length===1&&/wird installiert/.test(await p.locator('#meldung').innerText())&&!await p.locator('#app').isVisible());
  const h=await seite({});ok('am Handy kein App-Knopf',!await h.locator('#app').isVisible());
  const a=await seite({app:1},{w:1280,pc:1});ok('Symbol gesetzt',(await log(a,'symbol'))[0]>800,await log(a,'symbol'));await a.getByRole('button',{name:'Meldungen einschalten'}).click();await a.waitForTimeout(80);ok('keine Meldung für Altes',(await log(a,'melden')).length===0);
  await a.evaluate(()=>window.NEU({id:'mneu',title:'MUSE_2026-12-26_1946_erledigt.md',mimeType:'text/markdown',createdTime:new Date().toISOString(),text:'fertig'}));await a.locator('#neuladen').click();await a.waitForTimeout(500);const m=await log(a,'melden');ok('Meldung bei neuer Nachricht',m.length===1&&m[0].body==='Muse hat geschrieben: Erledigt',JSON.stringify(m));ok('keine JS-Fehler D',![...p.err,...h.err,...a.err].length,[...p.err,...h.err,...a.err])})(),
 (async()=>{for(const v of [{w:360},{w:390},{w:768,pc:1},{w:1280,pc:1}]){const p=await seite({},v);const d=await p.evaluate(()=>({q:document.documentElement.scrollWidth-innerWidth,klein:[...document.querySelectorAll('button,summary,a:not(.text p a)')].filter(e=>e.offsetParent&&e.getBoundingClientRect().height<43).map(e=>e.textContent.slice(0,30))}));ok('kein Quer-Scrollen '+v.w,d.q<=0,d.q);ok('Tippflächen '+v.w,!d.klein.length,d.klein);if(bilder)await p.screenshot({path:`b${v.w}.png`,fullPage:v.w<700})}
  const p=await seite({},{w:390,dunkel:1});if(bilder)await p.screenshot({path:'bdunkel.png',fullPage:true})})()
 ]);
 await b.close();console.log(`${gut} gut, ${schlecht} Fehler`);process.exit(schlecht?1:0)})();
