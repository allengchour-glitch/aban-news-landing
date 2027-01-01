// Nur simulierte Stripe-Antworten und Demo-IDs; keine Käufe oder Netzaufrufe.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { createInflateRaw, inflateRawSync } from 'node:zlib';
import { Duplex } from 'node:stream';
import vm from 'node:vm';
const source=readFileSync(new URL('./api/kit-download.js',import.meta.url),'utf8');
const api=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const downloadScript=readFileSync(new URL('../js/kit-download.js',import.meta.url),'utf8');
// Mit Python zipfile gebaut. Ein Eintrag demo.txt mit dem Inhalt demo.
const demoZip=Buffer.from('UEsDBBQAAAAAAAAAIQCg30LWBAAAAAQAAAAIAAAAZGVtby50eHRkZW1vUEsBAhQDFAAAAAAAAAAhAKDfQtYEAAAABAAAAAgAAAAAAAAAAAAAAIABAAAAAGRlbW8udHh0UEsFBgAAAAABAAEANgAAACoAAAAAAA==','base64');
// Python zipfile mit hilfe.txt (gespeichert) und demo.txt (Deflate).
const gemischt=Buffer.from('UEsDBBQAAAAAAAAAIQDQQO6zBQAAAAUAAAAJAAAAaGlsZmUudHh0TGVzZW5QSwMEFAAAAAgAAAAhABQNjr8QAAAApQAAAAgAAABkZW1vLnR4dAtIzE4tyczLSMwpCRi0TABQSwECFAMUAAAAAAAAACEA0EDuswUAAAAFAAAACQAAAAAAAAAAAAAAgAEAAAAAaGlsZmUudHh0UEsBAhQDFAAAAAgAAAAhABQNjr8QAAAApQAAAAgAAAAAAAAAAAAAAIABLAAAAGRlbW8udHh0UEsFBgAAAAACAAIAbQAAAGIAAAAAAA==','base64');
// Node 20 aus der CI unterstützt deflate-raw erst über zlib.
let entpacker=DecompressionStream;
try{new entpacker('deflate-raw');}catch{
 entpacker=class {
  constructor(format){
   assert.equal(format,'deflate-raw');
   return Duplex.toWeb(createInflateRaw());
  }
 };
}
const dateiAntwort=(inhalt=demoZip,typ='application/zip',status=200)=>
 new Response(inhalt,{status,headers:{'Content-Type':typ}});
let checks=0;
const env={STRIPE_API_KEY:'demo-key',DOWNLOAD_SALT:'demo-salt',ASSETS:{}};
const paid={id:'cs_test_demo',payment_status:'paid',metadata:{slug:'demo-kit'}};
async function request({config=env,id='cs_test_demo',query='session_id='+encodeURIComponent(id),status=200,body=paid,fail=false,
   verifyHang=false,bodyHang=false,capture=null,fileStatus=200,fileType='application/zip',fileSize='1024',fileFail=false,fileHang=false}={}){
 let calls=0,assetCalls=0;
 globalThis.fetch=async(url,options)=>{
  calls++;assert.equal(url,'https://api.stripe.com/v1/checkout/sessions/cs_test_demo');
  assert.equal(options.headers.Authorization,'Bearer demo-key');assert.ok(options.signal);
  if(fail)throw new Error('Demo-Netzfehler');
  if(verifyHang)return new Promise(resolve=>capture(resolve,options.signal));
  if(bodyHang)return {status:200,ok:true,json:()=>new Promise(resolve=>capture(resolve,options.signal))};
  return new Response(JSON.stringify(body),{status});
 };
 const assets={fetch:async req=>{
  assetCalls++;
  assert.equal(req.method,'HEAD');assert.equal(req.redirect,'manual');assert.ok(req.signal);
  assert.equal(req.url,'https://demo.invalid/downloads/kits/'+createHash('sha256').update(body.metadata.slug+':demo-salt').digest('hex').slice(0,24)+'.zip');
  assert.equal(req.headers.get('authorization'),null);assert.equal(req.headers.get('cookie'),null);
  if(fileFail)throw new Error('Demo-Dateifehler');
  if(fileHang)return new Promise(()=>{});
  const headers={};if(fileType!==null)headers['Content-Type']=fileType;if(fileSize!==null)headers['Content-Length']=fileSize;
  return new Response(null,{status:fileStatus,headers});
 }};
 const response=await api.onRequestGet({request:new Request('https://demo.invalid/api/kit-download?'+query,{headers:{Cookie:'nur-demo=privat'}}),env:{...config,...(config.ASSETS?{ASSETS:assets}:{})}});
 assert.equal(response.headers.get('cache-control'),'no-store');
 return {status:response.status,data:await response.json(),calls,assetCalls};
}
for(const config of [{STRIPE_API_KEY:'demo-key'},{...env,DOWNLOAD_SALT:'  '},{DOWNLOAD_SALT:'demo-salt'}]){
 const r=await request({config});assert.equal(r.status,503);assert.equal(r.calls,0);assert.ok(!r.data.url);checks++;
}
{
 const r=await request({config:{...env,STRIPE_API_KEY:' demo-key ',DOWNLOAD_SALT:' demo-salt\n'}});
 assert.equal(r.status,200);assert.equal(r.data.url,'/downloads/kits/'+createHash('sha256').update('demo-kit:demo-salt').digest('hex').slice(0,24)+'.zip');checks++;
}
for(const payment_status of ['unpaid','no_payment_required']){
 const r=await request({body:{...paid,payment_status}});assert.equal(r.status,402);assert.ok(!r.data.url);assert.equal(r.assetCalls,0);checks++;
}
// Unbekannter Anbieterstatus ist keine bestätigte unvollständige Zahlung.
for(const payment_status of ['', 'pending', 'PAID', 'paid ', 'failed', 'unknown']){
 const r=await request({body:{...paid,payment_status}});
 assert.equal(r.status,502,'Unbekannter Status: '+JSON.stringify(payment_status));
 assert.equal(r.assetCalls,0);assert.ok(!r.data.url);assert.ok(!r.data.status);
 assert.doesNotMatch(r.data.error,/nicht abgeschlossen/);checks++;
}
{
 const gestort=await request({body:{...paid,payment_status:'unknown'}});
 assert.equal(gestort.status,502);assert.equal(gestort.assetCalls,0);
 const erneut=await request();assert.equal(erneut.status,200);
 assert.equal(erneut.assetCalls,1);assert.equal(erneut.data.ok,true);checks++;
}
for(const status of [401,403,429,500]){
 const r=await request({status});assert.equal(r.status,503);assert.ok(!r.data.url);assert.equal(r.calls,1);checks++;
}
assert.equal((await request({status:404})).status,404);checks++;
assert.equal((await request({fail:true})).status,502);checks++;
for(const body of [null,{},'kein Objekt']){assert.equal((await request({body})).status,502);checks++;}
assert.equal((await request({body:{...paid,metadata:{}}})).status,422);checks++;
for(const slug of [123,{},[],true]){
 const r=await request({body:{...paid,metadata:{slug}}});assert.equal(r.status,422);assert.equal(r.data.code,'product_unassigned');assert.equal(r.assetCalls,0);assert.ok(!r.data.url);checks++;
}
{
 const r=await request({body:{...paid,metadata:{slug:'Demo_Kit'}}});assert.equal(r.status,200);assert.equal(r.assetCalls,1);checks++;
}
{
 const r=await request({config:{...env,ASSETS:null}});assert.equal(r.status,503);assert.equal(r.calls,0);assert.equal(r.assetCalls,0);checks++;
}
for(const fileStatus of [301,302,404,429,500]){
 const r=await request({fileStatus});assert.equal(r.status,503);assert.equal(r.data.code,"file_unavailable");assert.equal(r.calls,1);assert.equal(r.assetCalls,1);assert.ok(!r.data.url);checks++;
}
for(const fileType of ['text/html','application/json',null]){
 const r=await request({fileType});assert.equal(r.status,503);assert.ok(!r.data.url);checks++;
}
for(const fileSize of ['0','21','kaputt']){
 const r=await request({fileSize});assert.equal(r.status,503);assert.ok(!r.data.url);checks++;
}
for(const fileType of ['application/zip','application/x-zip-compressed','application/octet-stream','Application/ZIP; charset=binary']){
 const r=await request({fileType,fileSize:null});assert.equal(r.status,200);assert.equal(r.assetCalls,1);assert.ok(r.data.url);checks++;
}
{
 const r=await request({fileFail:true});assert.equal(r.status,503);assert.equal(r.data.code,"file_unavailable");assert.equal(r.assetCalls,1);assert.ok(!r.data.url);checks++;
}
{
 const start=Date.now(),r=await request({fileHang:true});assert.equal(r.status,503);assert.equal(r.data.code,"file_unavailable");assert.ok(Date.now()-start<6000);assert.equal(r.assetCalls,1);assert.ok(!r.data.url);checks++;
}
{
 const r=await request({id:'../fremd'});assert.equal(r.status,400);assert.equal(r.calls,0);checks++;
}
const bestellung='session_id=cs_test_demo';
const unklar=['session_id=cs_test_demo','session_id=cs_test_zwei','slug=', 'slug=demo%20kit',
 'slug=demo-kit&slug=demo-kit','slug=demo-kit&slug=en-demo-kit'];
for(const extra of unklar){
 const r=await request({query:bestellung+'&'+extra});
 assert.equal(r.status,400);assert.equal(r.calls,0);assert.equal(r.assetCalls,0);assert.ok(!r.data.url);checks++;
}
for(const id of [undefined,null,'cs_test_zwei',['cs_test_demo']]){
 const r=await request({body:{...paid,id}});
 assert.equal(r.status,502);assert.equal(r.assetCalls,0);assert.ok(!r.data.url);checks++;
}
for(const slug of [' ', ' demo-kit','demo kit','demo-kit/']){
 const r=await request({body:{...paid,metadata:{slug}}});
 assert.equal(r.status,422);assert.equal(r.assetCalls,0);assert.ok(!r.data.url);checks++;
}
for(const slug of ['en-demo-kit','Demo-Kit']){
 const r=await request({query:bestellung+'&slug='+slug});
 assert.equal(r.status,409);assert.equal(r.data.code,'product_mismatch');
 assert.equal(r.calls,1);assert.equal(r.assetCalls,0);assert.ok(!r.data.url && !r.data.slug);checks++;
}
{
 const r=await request({query:bestellung+'&slug=anderes',body:{...paid,payment_status:'unpaid'}});
 assert.equal(r.status,402);assert.equal(r.assetCalls,0);assert.ok(!r.data.url);checks++;
}
// Die Achtsekundenfrist muss auch greifen, wenn ein Adapter das Abort-Signal
// nicht weitergibt. Nur Demo-Antworten; die Testuhr wartet keine acht Sekunden.
for(const mode of ['verifyHang','bodyHang']){
 const realSet=globalThis.setTimeout,realClear=globalThis.clearTimeout;
 const timers=new Map();let timerId=0,finish,signal;
 globalThis.setTimeout=(fn,ms)=>{timers.set(++timerId,{fn,ms});return timerId;};
 globalThis.clearTimeout=id=>timers.delete(id);
 try{
  const pending=request({[mode]:true,capture:(resolve,s)=>{finish=resolve;signal=s;}});
  await new Promise(resolve=>setImmediate(resolve));
  const deadline=[...timers.values()].find(t=>t.ms===8000);assert.ok(deadline);deadline.fn();
  const expired=Symbol('noch blockiert');
  const r=await Promise.race([pending,new Promise(resolve=>setImmediate(()=>resolve(expired)))]);
  assert.notEqual(r,expired,mode+': Abbruchsignal allein beendet die Verifizierung nicht');
  assert.equal(r.status,502);assert.equal(r.calls,1);assert.equal(r.assetCalls,0);assert.ok(!r.data.url);
  assert.equal(signal.aborted,true);assert.equal(timers.size,0);checks++;
  finish(mode==='verifyHang'?new Response(JSON.stringify(paid),{status:200}):paid);
  await new Promise(resolve=>setImmediate(resolve));
  const recovered=await request();assert.equal(recovered.status,200);assert.equal(recovered.calls,1);assert.equal(recovered.assetCalls,1);assert.equal(timers.size,0);checks++;
 }finally{globalThis.setTimeout=realSet;globalThis.clearTimeout=realClear;}
}
for(const lang of ['de','en']){
const html=readFileSync(new URL(lang==='de'?'../danke-kit.html':'../en/danke-kit.html',import.meta.url),'utf8');
const kaufWarnung=lang==='de'?/nicht nochmals kaufen/:/do not buy again/i;
const bestellkennung=lang==='de'?/Bestellkennung/:/order reference/i;
const downloadWort=lang==='de'?/Kit herunterladen/:/Download kit/;
const script=html.match(/<script>\s*([\s\S]*?)<\/script>/)[1];
assert.ok(html.includes('<script src="/js/kit-download.js"></script>'));
const settle=()=>new Promise(resolve=>setImmediate(resolve));
function page(replies,search='?session_id=cs_test_demo',statuses=[],browser={}){
 const abrufe=[],gespeichert=[],freigegeben=[];
 let link,blob;
 const box={
  contains(element){return !!link&&element===link;},
  querySelector(selector){
   assert.equal(selector,'a[download]');
   link={
    download:this.innerHTML.match(/download="([^"]+)"/)[1],
    href:this.innerHTML.match(/href="([^"]+)"/)[1],
    getAttribute(name){return this[name];},
    setAttribute(name,value){this[name]=value;},
    removeAttribute(name){delete this[name];},
    addEventListener(name,fn){this[name+'Handler']=fn;},
    click(){
     let gestoppt=false;
     const ende=this.clickHandler?.({preventDefault(){gestoppt=true;}});
     if(!gestoppt)gespeichert.push({name:this.download,url:this.href,blob});
     return ende;
    }
   };
   return link;
  },
  focus(){
   assert.equal(button.hidden,false);
   if(!this.contains(context.document.activeElement))assert.equal(button.disabled,false);
   assert.equal(this.tabIndex,-1);
   context.document.activeElement=this;
  },
  set textContent(t){link=null;this.innerHTML='';this.text=t;},get textContent(){return this.text;}
 };
 box.textContent=html.match(/<div [^>]*id="box"[^>]*>(.*?)<\/div>/s)[1].replace(/<[^>]+>/g,'');
 const button={textContent:html.match(/<button[^>]*id="erneut"[^>]*>(.*?)<\/button>/)[1],
  hidden:true,disabled:!!browser.gesperrt,addEventListener(type,fn){this.click=fn;}};
 let calls=0;const timers=new Map();let timerId=0;
 const context={document:{activeElement:null,getElementById:id=>id==='box'?box:button},location:{search},URLSearchParams,
  AbortController:browser.controller||AbortController,
  Response,Blob,DecompressionStream:browser.entpacker||entpacker,URL:{
   createObjectURL(datei){blob=datei;return 'blob:demo';},
   revokeObjectURL(url){freigegeben.push(url);}
  },
  setTimeout:(fn,ms)=>{
   assert.equal(ms,link?60000:15000);
   const id=++timerId;
   timers.set(id,()=>{timers.delete(id);fn();});return id;
  },clearTimeout:id=>timers.delete(id),
  fetch(url,opts){
   assert.equal(opts.cache,'no-store');assert.equal(opts.referrerPolicy,'no-referrer');
   assert.equal('signal' in opts,browser.fehlt!=='AbortController');
   if(url.startsWith('/downloads/')){
    abrufe.push({url,opts});
    return browser.zip();
   }
   const status=statuses[calls]??200;const data=replies[calls++];if(data instanceof Error)return Promise.reject(data);
   if(typeof data==='function')return Promise.resolve(data(url));
   return Promise.resolve({status,ok:status>=200&&status<300,json:async()=>data});
  }
 };
 if(!browser.ohneSkript)vm.runInNewContext(downloadScript,context);
 if(browser.fehlt)context[browser.fehlt]=undefined;
 vm.runInNewContext((browser.ohneFinally?'Promise.prototype.finally=undefined;':'')+script,context);
 return {box,button,abrufe,gespeichert,freigegeben,get link(){return link;},document:context.document,calls:()=>calls,expire:()=>{for(const fn of [...timers.values()])fn();},timers};
}
{
 const p=page([{error:'Zahlung noch nicht bestätigt.'},{ok:true,url:'/downloads/kits/'+ 'a'.repeat(24)+'.zip'}]);
 await settle();assert.equal(p.calls(),1);assert.equal(p.button.hidden,false);assert.match(p.box.textContent,kaufWarnung);
 p.button.click();assert.equal(p.button.disabled,true);await settle();assert.equal(p.calls(),2);assert.equal(p.button.hidden,false);assert.match(p.box.innerHTML,downloadWort);checks++;
}
{
 const p=page([new Error('Demo offline')]);await settle();assert.equal(p.button.hidden,false);assert.equal(p.button.disabled,false);checks++;
}
{
 const p=page([{ok:true,url:'https://fremd.invalid/datei'}]);await settle();assert.equal(p.button.hidden,false);assert.ok(!p.box.innerHTML.includes('fremd.invalid'));checks++;
}
{
 const p=page([{error:'<img src=x onerror=alert(1)>'}]);await settle();if(lang==='de')assert.match(p.box.textContent,/<img/);assert.equal(p.box.innerHTML,'');checks++;
}
{
 const p=page([], '');await settle();assert.equal(p.calls(),0);assert.equal(p.button.hidden,true);checks++;
}
{
 let finish;const hanging=new Promise(resolve=>{finish=resolve;});
 const p=page([hanging,{ok:true,url:'/downloads/kits/'+'b'.repeat(24)+'.zip'}]);
 await settle();assert.equal(p.button.hidden,true);assert.equal(p.calls(),1);
 p.expire();await settle();assert.equal(p.button.hidden,false);assert.equal(p.button.disabled,false);assert.match(p.box.textContent,kaufWarnung);assert.equal(p.calls(),1);checks++;
 p.button.click();await settle();assert.equal(p.calls(),2);assert.match(p.box.innerHTML,downloadWort);assert.equal(p.timers.size,0);checks++;
 finish({ok:true,url:'/downloads/kits/'+'c'.repeat(24)+'.zip'});await settle();assert.ok(!p.box.innerHTML.includes('c'.repeat(24)));assert.equal(p.calls(),2);checks++;
}
// Fehlende/defekte Rückkehrkennung ist kein Grund für einen erneuten Kauf.
for (const search of ['', '?session_id=', '?session_id=ungueltig', '?session_id=%3Cimg%3E']) {
 const p=page([],search);await settle();
 assert.equal(p.calls(),0);assert.equal(p.button.hidden,true);assert.equal(p.timers.size,0);
 assert.match(p.box.textContent,bestellkennung);assert.match(p.box.textContent,kaufWarnung);
 assert.doesNotMatch(p.box.textContent,/Bitte über den Shop kaufen/);checks++;
}
for(const extra of unklar){
 const p=page([], '?'+bestellung+'&'+extra);await settle();
 assert.equal(p.calls(),0);assert.equal(p.button.hidden,true);assert.equal(p.timers.size,0);
 assert.match(p.box.textContent,kaufWarnung);assert.match(p.box.textContent,bestellkennung);checks++;
}
const erwartet=lang==='de'?'demo-kit':'en-demo-kit';
const rueckkehr='?slug='+erwartet+'&'+bestellung+'&quelle=demo';
const passend={ok:true,slug:erwartet,url:'/downloads/kits/'+'a'.repeat(24)+'.zip'};
// Der Download steht vor der Prüftaste. Beim Ausblenden der Taste muss
// der Fokus vor dem Ergebnis bleiben, auch wenn erst der nächste Lauf gelingt.
{
 const p=page([{code:'product_unassigned'},{code:'file_unavailable'},passend],rueckkehr,[422,503,200]);
 await settle();assert.equal(p.document.activeElement,null);
 for(const bereit of [false,true]){
  p.document.activeElement=p.button;
  p.button.click();
  assert.equal(p.document.activeElement,p.box);
  await settle();
  assert.equal(p.document.activeElement,p.box);
  assert.equal(p.box.innerHTML.includes('download="'),bereit);
  assert.equal(p.button.hidden,false);checks++;
 }
}
// Wer während des Wartens zum Support wechselt, behält den Fokus dort.
{
 const p=page([new Error('offline'),passend,passend],rueckkehr);
 await settle();
 p.document.activeElement=p.button;p.button.click();
 const support={};p.document.activeElement=support;
 await settle();assert.match(p.box.innerHTML,downloadWort);
 assert.equal(p.document.activeElement,support);checks++;
 // Auch ein Aufruf ohne Fokus auf der Taste darf ihn nicht versetzen.
 p.button.click();await settle();
 assert.equal(p.document.activeElement,support);checks++;
}
// Die Rückkehradresse mit Bestellkennung gehört auch bei internen Links
// und beim Laden der Navigation nicht in den Herkunftsverweis.
assert.match(html.split(/<script\b/i)[0],/<meta name="referrer" content="no-referrer">/);checks++;
function pruefeDateiname(p,url,name){
 const a=p.box.innerHTML.match(/<a\b[^>]*>/)?.[0]||'';
 assert.ok(a.includes('href="'+url+'"'));
 assert.ok(a.includes('download="'+name+'"'));
 assert.ok(p.box.innerHTML.includes('<bdi>'+name+'</bdi>'));
 assert.doesNotMatch(p.box.innerHTML,/cs_test_demo|session_id/);
 assert.equal(p.button.textContent,lang==='de'?'Download erneut prüfen':'Check download again');
 assert.equal(p.calls(),1);assert.equal(p.button.hidden,false);checks++;
}
// Alte Links ohne Produktangabe verwenden nur die bestätigte Antwort.
for(const slug of [undefined,erwartet,'Demo_Kit']){
 const p=page([{...passend,slug}]);await settle();
 pruefeDateiname(p,passend.url,slug?'aban-'+slug+'.zip':'aban-kit.zip');
}
for(const slug of ['../falsch','falsch" onclick="test','<img>',[erwartet],null]){
 const p=page([{...passend,slug}]);await settle();
 assert.equal(p.box.innerHTML,'');assert.equal(p.button.hidden,false);checks++;
}
// Alle freigeschalteten Kennungen durch Funktion und Seite führen.
// Nur der Katalog ist echt. Zahlung und Dateikopf bleiben simuliert.
const katalog=JSON.parse(readFileSync(new URL(lang==='de'?'../data/shop-products.json':'../data/shop-products-en.json',import.meta.url)));
const namen=new Set();
for(const {slug,buy} of katalog){
 if(!buy)continue;
 let lauf;
 const p=page([url=>{
   lauf=request({query:url.split('?')[1],body:{...paid,metadata:{slug}}});
   return lauf.then(r=>Response.json(r.data,{status:r.status}));
 }],'?'+bestellung+'&slug='+slug);
 const r=await lauf;await settle();
 assert.equal(r.status,200);assert.equal(r.assetCalls,1);
 const name='aban-'+slug+'.zip';
 pruefeDateiname(p,r.data.url,name);
 assert.ok(!namen.has(name.toLowerCase()));namen.add(name.toLowerCase());
}
assert.ok(namen.size>0);checks++;
// Eingebettete Browser können den Knopfzustand wiederherstellen oder
// einzelne Funktionen vermissen. Keine lokale Freigabe und keine Dauerschleife.
for(const fehlt of ['fetch','Promise','URLSearchParams']){
 const p=page([passend],rueckkehr,[],{fehlt});await settle();
 assert.equal(p.calls(),0);assert.equal(p.timers.size,0);assert.equal(p.button.hidden,true);
 assert.match(p.box.textContent,kaufWarnung);assert.match(p.box.textContent,/JavaScript/);
 assert.equal(p.box.innerHTML,'');checks++;
}
for(const browser of [{gesperrt:true},{fehlt:'AbortController'},{ohneFinally:true}]){
 const p=page([{...passend,slug:'fremd'},passend],rueckkehr,[],browser);await settle();
 assert.equal(p.calls(),1);assert.equal(p.button.hidden,false);assert.equal(p.button.disabled,false);
 assert.match(p.box.textContent,kaufWarnung);assert.equal(p.box.innerHTML,'');assert.equal(p.timers.size,0);
 p.button.click();p.button.click();await settle();assert.equal(p.calls(),2);
 assert.match(p.box.innerHTML,downloadWort);assert.equal(p.timers.size,0);checks++;
}
{
 const p=page([()=>{throw new TypeError('Start fehlgeschlagen');},passend],rueckkehr);
 await settle();assert.equal(p.calls(),1);assert.equal(p.timers.size,0);
 assert.equal(p.button.hidden,false);assert.equal(p.button.disabled,false);
 assert.match(p.box.textContent,kaufWarnung);assert.equal(p.box.innerHTML,'');
 p.button.click();await settle();assert.equal(p.calls(),2);assert.match(p.box.innerHTML,downloadWort);checks++;
}
{
 let fertig;
 const p=page([()=>Promise.resolve({ok:true,json:()=>new Promise(resolve=>{fertig=resolve;})}),passend],
   rueckkehr,[],{fehlt:'AbortController',ohneFinally:true});
 await settle();p.expire();await settle();
 assert.equal(p.calls(),1);assert.equal(p.timers.size,0);assert.equal(p.box.innerHTML,'');
 assert.equal(p.button.hidden,false);assert.equal(p.button.disabled,false);assert.match(p.box.textContent,kaufWarnung);
 p.button.click();await settle();assert.ok(p.box.innerHTML.includes(passend.url));
 const link=p.box.innerHTML;
 fertig({...passend,url:'/downloads/kits/'+'b'.repeat(24)+'.zip'});await settle();
 assert.equal(p.box.innerHTML,link);assert.equal(p.calls(),2);assert.equal(p.timers.size,0);checks++;
}
for(const falsch of [{slug:'anderes'},{slug:undefined},{slug:''},{slug:[erwartet]},{url:[passend.url]}]){
 const p=page([{...passend,...falsch},passend],rueckkehr);await settle();
 assert.equal(p.box.innerHTML,'');assert.equal(p.button.hidden,false);assert.match(p.box.textContent,kaufWarnung);
 p.button.click();await settle();assert.equal(p.calls(),2);assert.match(p.box.innerHTML,downloadWort);checks++;
}
// Echter Inlineclient und echte Funktion, nur Stripe und Dateiköpfe simuliert.
for(const alt of [false,true]){
 const laeufe=[];
 function antwort(slug){
  return url=>{
   const lauf=request({query:url.split('?')[1],body:{...paid,metadata:{slug}}});
   laeufe.push({url,lauf});
   return lauf.then(r=>Response.json(r.data,{status:r.status}));
  };
 }
 const p=page(alt?[antwort(erwartet)]:[antwort('anderes'),antwort(erwartet)],alt?'?'+bestellung:rueckkehr);
 const ziel='/api/kit-download?'+bestellung+(alt?'':'&slug='+erwartet);
 assert.equal(laeufe[0].url,ziel);
 const zuerst=await laeufe[0].lauf;await settle();
 if(!alt){
  assert.equal(zuerst.status,409);assert.equal(zuerst.assetCalls,0);assert.equal(p.box.innerHTML,'');
  assert.match(p.box.textContent,lang==='de'?/zuordnen/:/match the package/);
  assert.match(p.box.textContent,kaufWarnung);assert.equal(p.button.hidden,false);assert.equal(p.calls(),1);
  p.button.click();p.button.click();assert.equal(p.calls(),2);assert.equal(laeufe[1].url,ziel);checks++;
 }
 const fertig=await laeufe.at(-1).lauf;await settle();
 assert.equal(fertig.status,200);assert.equal(fertig.assetCalls,1);assert.equal(fertig.data.slug,erwartet);
 assert.match(p.box.innerHTML,downloadWort);assert.ok(p.box.innerHTML.includes(fertig.data.url));
 assert.equal(p.button.hidden,false);assert.equal(p.timers.size,0);checks++;

 // Auch ein vorhandener Rückkehr-Slug kann fehlende Stripe-Metadaten nicht ersetzen.
 const ohnePaket=page([antwort(undefined),antwort(' '),antwort(erwartet)],alt?'?'+bestellung:rueckkehr);
 assert.equal(laeufe.at(-1).url,ziel);
 for(let i=0;i<2;i++){
  const r=await laeufe.at(-1).lauf;await settle();
  assert.equal(r.status,422);assert.equal(r.assetCalls,0);assert.ok(!r.data.url);
  assert.equal(ohnePaket.box.innerHTML,'');assert.match(ohnePaket.box.textContent,kaufWarnung);
  assert.match(ohnePaket.box.textContent,lang==='de'?/Zahlung bestätigt.*Support.*Kaufdatum/:/Payment confirmed.*support.*purchase date/);
  assert.doesNotMatch(ohnePaket.box.textContent,/cs_test_demo|session_id|kurz warten|wait a moment/);
  assert.equal(ohnePaket.button.textContent,lang==='de'?'Zuordnung erneut prüfen':'Check order again');
  assert.equal(ohnePaket.button.hidden,false);assert.equal(ohnePaket.button.disabled,false);assert.equal(ohnePaket.timers.size,0);
  assert.equal(ohnePaket.calls(),i+1);
  ohnePaket.button.click();ohnePaket.button.click();assert.equal(laeufe.at(-1).url,ziel);checks++;
 }
 const zugeordnet=await laeufe.at(-1).lauf;await settle();
 assert.equal(zugeordnet.status,200);assert.equal(zugeordnet.assetCalls,1);assert.equal(zugeordnet.data.slug,erwartet);
 assert.equal(ohnePaket.calls(),3);
 assert.equal(ohnePaket.button.textContent,lang==='de'?'Download erneut prüfen':'Check download again');
 assert.match(ohnePaket.box.innerHTML,downloadWort);assert.ok(ohnePaket.box.innerHTML.includes(zugeordnet.data.url));
 assert.equal(ohnePaket.button.hidden,false);assert.equal(ohnePaket.timers.size,0);checks++;
}
// Nur Status und Fehlercode zusammen belegen eine bezahlte, nicht zugeordnete Bestellung.
for(const [status,code] of [[422,undefined],[422,'file_unavailable'],[402,'product_unassigned'],[503,'product_unassigned']]){
 const p=page([{code}],rueckkehr,[status]);await settle();
 assert.equal(p.box.innerHTML,'');assert.doesNotMatch(p.box.textContent,/Zahlung bestätigt|Payment confirmed/);
 assert.equal(p.button.textContent,lang==='de'?'Zahlung erneut prüfen':'Check payment again');checks++;
}
// Nach der Freigabe fällt die Datei aus. Beim erneuten Prüfen darf der alte Link
// nicht stehen bleiben. Nur bei bestätigter Zahlung die Dateistörung melden.
{
 const bezahlt=lang==='de'?/Zahlung bestätigt/:/Payment confirmed/;
 const links=[];
 let lauf;
 function pruefung(optionen){
  return url=>{
   links.push(url);
   lauf=request({query:url.split('?')[1],body:{...paid,metadata:{slug:erwartet}},...optionen});
   return lauf.then(r=>Response.json(r.data,{status:r.status}));
  };
 }
 const p=page([passend,pruefung({fileStatus:404}),pruefung({status:503}),pruefung({})],rueckkehr);
 await settle();
 assert.ok(p.box.innerHTML.includes(passend.url));assert.equal(p.button.hidden,false);
 for(const status of ['Datei','Stripe','bereit']){
  p.button.click();p.button.click();
  assert.equal(p.button.disabled,true);assert.equal(p.box.innerHTML,'');
  const r=await lauf;await settle();
  assert.equal(p.button.disabled,false);assert.equal(p.button.hidden,false);
  if(status==='bereit'){
   assert.equal(r.status,200);assert.ok(p.box.innerHTML.includes(r.data.url));
   assert.ok(!p.box.innerHTML.includes(passend.url));
  }else{
   assert.equal(r.status,503);assert.equal(p.box.innerHTML,'');
   assert.equal(bezahlt.test(p.box.textContent),status==='Datei');
   assert.equal(p.box.textContent.split(kaufWarnung).length,2);
  }
  checks++;
 }
 assert.equal(p.calls(),4);assert.equal(links.length,3);assert.equal(new Set(links).size,1);
 assert.equal(p.timers.size,0);checks++;
}
// Der Dateikopf war noch in Ordnung. Der Klick selbst muss Störungen erkennen.
// Auch der zweite Eintrag bleibt nach der Änderung entpackbar und gleich lang.
const gekippt=Buffer.from(gemischt);
gekippt[82]^=32;
const inhalt=zip=>inflateRawSync(zip.subarray(82,98));
assert.equal(inhalt(gekippt).length,inhalt(gemischt).length);
assert.notDeepEqual(inhalt(gekippt),inhalt(gemischt));
// Beide Grössenangaben ändern, damit der Lesetest den Fehler finden muss.
function mitGroesse(n){
 const kopie=Buffer.from(gemischt);
 kopie.writeUInt32LE(n,44+22);
 kopie.writeUInt32LE(n,98+55+24);
 return kopie;
}
const unlesbar=Buffer.from(gemischt);
unlesbar[82]=0xff;
for(const schlecht of [
 // Gültige ZIPs ohne Produktinhalt (Python zipfile). Nur Ordner, leere Datei,
 // komprimierter Leerraum oder eine Anleitung im Unterordner.
 Buffer.from('UEsDBBQAAAAAAAAAIQAAAAAAAAAAAAAAAAAFAAAAZGVtby9QSwECFAMUAAAAAAAAACEAAAAAAAAAAAAAAAAABQAAAAAAAAAAAAAAgAEAAAAAZGVtby9QSwUGAAAAAAEAAQAzAAAAIwAAAAAA','base64'),
 Buffer.from('UEsDBBQAAAAAAAAAIQAAAAAAAAAAAAAAAAAIAAAAZGVtby50eHRQSwECFAMUAAAAAAAAACEAAAAAAAAAAAAAAAAACAAAAAAAAAAAAAAAgAEAAAAAZGVtby50eHRQSwUGAAAAAAEAAQA2AAAAJgAAAAAA','base64'),
 Buffer.from('UEsDBBQAAAAIAAAAIQD+3NzbBgAAAAQAAAAIAAAAZGVtby50eHRT4OTlAgBQSwECFAMUAAAACAAAACEA/tzc2wYAAAAEAAAACAAAAAAAAAAAAAAAgAEAAAAAZGVtby50eHRQSwUGAAAAAAEAAQA2AAAALAAAAAAA','base64'),
 Buffer.from('UEsDBBQAAAAIAAAAIQCuNz2nBwAAAAUAAAARAAAAZGVtby9BbkxlaVR1bmcubWTzyMxJSwUAUEsBAhQDFAAAAAgAAAAhAK43PacHAAAABQAAABEAAAAAAAAAAAAAAIABAAAAAGRlbW8vQW5MZWlUdW5nLm1kUEsFBgAAAAABAAEAPwAAADYAAAAAAA==','base64'),
 gekippt,unlesbar,mitGroesse(164),mitGroesse(166),
 // Nutzdaten, Kopf, CRC, Name, Verzeichniseinträge und Eintragszahl.
 ...[39,44,58,74,98+42,98+55+16,98+55+42,gemischt.length-12].map(stelle=>{
  const kopie=Buffer.from(gemischt);kopie[stelle]^=1;return kopie;
 })
]){
 let erster=true;
 const p=page([passend,passend],rueckkehr,[],{zip:()=>dateiAntwort(erster?schlecht:gemischt)});
 await settle();await p.link.click();
 assert.equal(p.gespeichert.length,0);assert.equal(p.link,null);
 assert.equal(p.button.disabled,false);assert.equal(p.button.hidden,false);
 assert.equal(p.abrufe.length,1);assert.equal(p.calls(),1);assert.equal(p.timers.size,0);
 assert.match(p.box.textContent,kaufWarnung);
 erster=false;p.button.click();await settle();await p.link.click();
 assert.equal(p.abrufe.length,2);assert.equal(p.calls(),2);
 assert.equal(p.gespeichert.length,1);
 assert.deepEqual(Buffer.from(await p.gespeichert[0].blob.arrayBuffer()),gemischt);
 checks++;
}
// Komprimierte demo.txt ohne Inhalt. Die Deflate-Daten selbst sind nicht leer.
const leerGepackt=Buffer.from('UEsDBBQAAAAIAAAAIQAAAAAAAgAAAAAAAAAIAAAAZGVtby50eHQDAFBLAQIUAxQAAAAIAAAAIQAAAAAAAgAAAAAAAAAIAAAAAAAAAAAAAACAAQAAAABkZW1vLnR4dFBLBQYAAAAAAQABADYAAAAoAAAAAAA=','base64');
for(const browser of [{fehlt:'DecompressionStream'},{entpacker:class {constructor(){throw new TypeError();}}}]){
 // Ohne Deflate bleiben entpackte Grösse und Gesamtgrenze prüfbar.
 for(const defekt of [leerGepackt,mitGroesse(64*1024*1024)]){
  const p=page([passend,passend],rueckkehr,[],{...browser,zip:()=>dateiAntwort(
    p.abrufe.length===1?defekt:gemischt)});
  await settle();await p.link.click();assert.equal(p.gespeichert.length,0);
  p.button.click();await settle();await p.link.click();assert.equal(p.gespeichert.length,1);checks++;
 }
}
// Die Frist endet auch bei blockiertem Entpacker. Keine verspätete Speicherung.
{
 let gestartet,weiter;
 const liest=new Promise(resolve=>{gestartet=resolve;});
 const halt=new Promise(resolve=>{weiter=resolve;});
 class Stockend {
  constructor(){
   return new TransformStream({transform(){gestartet();return halt;}});
  }
 }
 const p=page([passend,passend],rueckkehr,[],{entpacker:Stockend,zip:()=>dateiAntwort(
   p.abrufe.length===1?gemischt:demoZip)});
 await settle();const klick=p.link.click();await liest;
 assert.equal(p.button.disabled,true);p.expire();await klick;
 assert.equal(p.gespeichert.length,0);assert.equal(p.link,null);assert.equal(p.button.disabled,false);
 p.button.click();await settle();await p.link.click();weiter();await settle();
 assert.equal(p.gespeichert.length,1);assert.equal(p.abrufe.length,2);assert.equal(p.calls(),2);checks++;
}
for(const fehler of [
 ()=>dateiAntwort(demoZip,'text/html'),
 ()=>dateiAntwort(Buffer.alloc(demoZip.length,65)),
 ()=>dateiAntwort(demoZip.subarray(0,-1)),
 ()=>{const defekt=Buffer.from(demoZip);defekt[0]=0;return dateiAntwort(defekt);},
 ()=>{const defekt=Buffer.from(demoZip);defekt[defekt.readUInt32LE(defekt.length-6)]=0;return dateiAntwort(defekt);},
 ()=>dateiAntwort(demoZip,'application/zip',404),
 ()=>dateiAntwort(demoZip,'application/zip',206),
 ()=>{throw new Error('offline');}
]){
 let erster=true;
 const p=page([passend,passend],rueckkehr,[],{zip:()=>erster?fehler():dateiAntwort()});
 await settle();
 assert.equal(p.abrufe.length,0);
 p.document.activeElement=p.link;
 p.link.click();await settle();
 assert.equal(p.document.activeElement,p.box);
 assert.equal(p.link,null);assert.equal(p.gespeichert.length,0);
 assert.match(p.box.textContent,kaufWarnung);assert.match(p.box.textContent,/Zahlung bestätigt|Payment confirmed/);
 assert.equal(p.abrufe.length,1);assert.equal(p.calls(),1);assert.equal(p.timers.size,0);
 assert.equal(p.button.disabled,false);assert.equal(p.button.hidden,false);
 erster=false;p.button.click();await settle();
 p.link.click();p.link.click();p.button.click();await settle();
 assert.equal(p.calls(),2);assert.equal(p.abrufe.length,2);
 const {url,opts}=p.abrufe[1];
 assert.equal(url,passend.url);assert.equal(opts.redirect,'error');
 assert.equal(opts.mode,'same-origin');assert.equal(opts.credentials,'omit');
 assert.equal(p.gespeichert.length,1);assert.equal(p.gespeichert[0].url,'blob:demo');
 assert.equal(p.gespeichert[0].name,'aban-'+erwartet+'.zip');
 assert.deepEqual(Buffer.from(await p.gespeichert[0].blob.arrayBuffer()),demoZip);
 p.link.click();assert.equal(p.gespeichert.length,2);assert.equal(p.abrufe.length,2);
 p.expire();assert.deepEqual(p.freigegeben,['blob:demo']);assert.equal(p.link.href,passend.url);checks++;
}
{
 // Erst beim Start des ZIP-Abrufs scheitert der Browser, vor Timer und Netz.
 let blockiert=false;
 class Controller extends AbortController {
  constructor(){if(blockiert)throw new TypeError('Start blockiert');super();}
 }
 const p=page([passend,passend],rueckkehr,[],{controller:Controller,zip:()=>dateiAntwort()});
 await settle();blockiert=true;await p.link.click();
 assert.equal(p.link,null);assert.match(p.box.textContent,kaufWarnung);
 assert.equal(p.button.disabled,false);assert.equal(p.button.hidden,false);
 assert.equal(p.timers.size,0);assert.equal(p.calls(),1);
 assert.equal(p.abrufe.length,0);assert.equal(p.gespeichert.length,0);
 blockiert=false;p.button.click();await settle();await p.link.click();
 assert.equal(p.calls(),2);assert.equal(p.abrufe.length,1);assert.equal(p.gespeichert.length,1);
 assert.deepEqual(Buffer.from(await p.gespeichert[0].blob.arrayBuffer()),demoZip);checks++;
}
for(const phase of ['antwort','inhalt'])for(const fehlt of [undefined,'AbortController']){
 let ende;
 const warten=new Promise(resolve=>{ende=resolve;});
 const p=page([passend,passend],rueckkehr,[],{fehlt,zip:()=>{
  if(phase==='antwort')return warten;
  const r=dateiAntwort();r.arrayBuffer=()=>warten;return r;
 }});
 await settle();p.link.click();await settle();
 assert.equal(p.button.disabled,true);assert.equal(p.timers.size,1);
 const support={};p.document.activeElement=support;
 p.expire();await settle();assert.equal(p.link,null);assert.equal(p.button.disabled,false);
 if(!fehlt)assert.equal(p.abrufe[0].opts.signal.aborted,true);
 assert.equal(p.document.activeElement,support);
 p.button.click();await settle();
 const neu=p.link;
 ende(phase==='antwort'?dateiAntwort():await dateiAntwort().arrayBuffer());await settle();
 assert.ok(neu);assert.equal(p.link,neu);assert.equal(p.gespeichert.length,0);
 assert.equal(p.abrufe.length,1);assert.equal(p.timers.size,0);checks++;
}
for(const typ of ['application/octet-stream','Application/X-Zip-Compressed; foo=bar']){
 const p=page([passend],rueckkehr,[],{zip:()=>dateiAntwort(demoZip,typ)});
 await settle();p.link.click();await settle();
 assert.equal(p.gespeichert.length,1);assert.equal(p.gespeichert[0].blob.type,'application/zip');checks++;
}
for(const browser of [{ohneSkript:true},{fehlt:'Blob'}]){
 const p=page([passend],rueckkehr,[],browser);await settle();
 pruefeDateiname(p,passend.url,'aban-'+erwartet+'.zip');
 assert.equal(p.abrufe.length,0);
}
// Widersprüchliche Transport-/Inhaltsantworten geben keinen Link frei.
for(const status of [402,429,500]){
 const p=page([{ok:true,url:'/downloads/kits/'+'d'.repeat(24)+'.zip'},
  {ok:true,url:'/downloads/kits/'+'e'.repeat(24)+'.zip'}],undefined,[status,200]);
 await settle();assert.equal(p.box.innerHTML,'','HTTP '+status+' darf keinen Download zeigen');
 assert.equal(p.button.hidden,false);assert.equal(p.calls(),1);assert.equal(p.timers.size,0);
 p.button.click();await settle();assert.match(p.box.innerHTML,downloadWort);
 assert.equal(p.calls(),2);assert.equal(p.button.hidden,false);checks++;
}
for(const ok of ['false','true',1,{}]){
 const p=page([{ok,url:'/downloads/kits/'+'f'.repeat(24)+'.zip'}]);
 await settle();assert.equal(p.box.innerHTML,'','Nur boolesch true gibt frei');
 assert.equal(p.button.hidden,false);assert.equal(p.calls(),1);checks++;
}
assert.doesNotMatch(html,/<h1>(Danke für deinen Kauf!|Thanks for your purchase!)/);checks++;
}
console.log(`${checks} ok, 0 Fehler`);
