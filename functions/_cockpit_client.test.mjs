// Tatsächlicher Cockpit-Problock mit lokalem DOM/Speicher und erfundenen Antworten.
// Optional: node functions/_cockpit_client.test.mjs /privater/pfad/cockpit-vorher.html
// Keine Lizenz-, Checkout-, Zahlungs- oder geschützten Downloadaufrufe.
import fs from 'node:fs';
import vm from 'node:vm';
const source=fs.readFileSync(process.argv[2]||new URL('../cockpit-app.html',import.meta.url),'utf8');
const start=source.indexOf('  /* ===== aban Pro (Lemon-Squeezy-Lizenz, optional) ===== */');
const end=source.indexOf('  /* ===== Darstellung + Demo + Reset ===== */',start);
if(start<0||end<=start)throw new Error('Tatsächlicher Cockpit-Problock fehlt.');
const pro=source.slice(start,end);
const helpers=source.slice(source.indexOf('  function get(k,d)'),source.indexOf('  var VATS='));
let ok=0,fehler=0;
function check(name,condition){if(condition)ok++;else{fehler++;console.log('FEHLER: '+name);}}
const flush=async()=>{for(let i=0;i<4;i++)await new Promise(resolve=>setImmediate(resolve));};
const deferred=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b;});return {promise,resolve,reject};};
const response=(data,status=200)=>({ok:status>=200&&status<300,status,json:async()=>data});
class Element{
  constructor(){this.style={};this.value='';this.disabled=false;this.events={};this._text='';this._html='';}
  set textContent(v){this._text=String(v);this._html='';}get textContent(){return this._text;}
  set innerHTML(v){this._html=String(v);this._text=String(v).replace(/<[^>]*>/g,'');}get innerHTML(){return this._html;}
  addEventListener(type,fn){this.events[type]=fn;}
  click(){if(!this.disabled)this.events.click?.call(this);}
}
function harness(phase='transport',stored={ok:true,tier:null,key:'DEMO-BESTEHEND'}){
  const nodes=new Map(),attrs=new Map(),writes=[],requests=[],messages=[],timers=new Map();let nextTimer=0;
  const data=new Map([['abanCockpit_pro',JSON.stringify(stored)],
    ['abanCockpit_stamm',JSON.stringify({firma:'Erfundener Demobetrieb'})],
    ['abanCockpit_rechnungen',JSON.stringify([{id:'DEMO-RECHNUNG',betrag:'123,45'}])]]);
  const businessBefore=JSON.stringify([...data].filter(([key])=>key!=='abanCockpit_pro'));
  for(const id of ['#pro_key','#pro_activate','#pro_remove','#pro_status','#finanz_lock','#f_tabs','#finanz_unlock'])nodes.set(id,new Element());
  const sections=[new Element(),new Element()];
  const context={LS:{getItem:key=>data.get(key)??null,setItem:(key,value)=>{data.set(key,value);writes.push([key,value]);}},
    $:selector=>nodes.get(selector)??null,$$:selector=>selector==='#v-finanz .lsec'?sections:[],
    document:{documentElement:{setAttribute:(key,value)=>attrs.set(key,value)}},
    toast:msg=>messages.push(msg),AbortController,
    setTimeout:(fn,ms)=>{timers.set(++nextTimer,{fn,ms});return nextTimer;},clearTimeout:id=>timers.delete(id),
    fetch:(url,options)=>{const pending=deferred(),record={url,options,pending,phase};requests.push(record);
      return phase==='transport'?pending.promise:Promise.resolve({ok:true,json:()=>pending.promise});}};
  vm.createContext(context);vm.runInContext(helpers+pro,context);context.renderProStatus();
  return {nodes,attrs,writes,requests,messages,timers,sections,
    getPro:()=>JSON.parse(data.get('abanCockpit_pro')),
    businessUnchanged:()=>JSON.stringify([...data].filter(([key])=>key!=='abanCockpit_pro'))===businessBefore,
    start(key='DEMO-A'){
      nodes.get('#pro_key').value=key;const count=requests.length;nodes.get('#pro_activate').click();
      const record=requests.length>count?requests.at(-1):null;
      if(record)record.timer=[...timers.keys()].at(-1);return record;
    },
    remove(){nodes.get('#pro_remove').click();},
    locked:()=>attrs.get('data-pro')==='0'&&nodes.get('#finanz_lock').style.display!=='none'
      &&nodes.get('#f_tabs').style.display==='none'&&sections.every(s=>s.style.display==='none'),
    status:()=>nodes.get('#pro_status').textContent,
    finish(record,kind='valid'){
      if(!record)return;
      if(kind==='frist'){timers.get(record.timer)?.fn();return;}
      if(kind==='fehler'){record.pending.reject(new Error('Erfundener Transport-/Inhaltsfehler'));return;}
      const body=kind==='valid'?{valid:true,tier:null}:kind==='invalid'?{valid:false,status:'invalid'}:{valid:'true'};
      record.pending.resolve(record.phase==='transport'?response(body,kind==='http500'?500:200):body);
    },
    correctRequest:record=>record?.url==='/api/pro-validate'&&record.options.method==='POST'
      &&record.options.headers['Content-Type']==='application/json'&&JSON.parse(record.options.body).license_key==='DEMO-A',
  };
}

// Positive Kontrollen führen Speicherung, echte Darstellung und Finanzsperre aus.
{
  const h=harness('transport',null);
  check('Gratisstart bleibt gesperrt und ohne automatische Anfrage',h.locked()&&h.requests.length===0);
  const first=h.start();await flush();
  check('Normale Prüfung sendet nur den eingegebenen Demoschlüssel',h.correctRequest(first)&&h.requests.length===1);
  check('Normale Prüfung sperrt Mehrfachklick und besitzt eine 15-Sekundenfrist',h.nodes.get('#pro_activate').disabled&&h.timers.get(first?.timer)?.ms===15000);
  h.nodes.get('#pro_activate').click();check('Pending-Doppelklick startet keinen zweiten Abruf',h.requests.length===1);
  h.finish(first);await flush();
  check('Normale Bestätigung speichert den geprüften Schlüssel',h.getPro()?.ok===true&&h.getPro()?.key==='DEMO-A');
  check('Normale Bestätigung zeigt Pro und entsperrt Finanzen',h.attrs.get('data-pro')==='1'&&h.nodes.get('#finanz_lock').style.display==='none'&&h.status().includes('Pro aktiv'));
  check('Normale Bestätigung bereinigt Timer und Bedienung',h.timers.size===0&&!h.nodes.get('#pro_activate').disabled);
  h.remove();await flush();
  check('Entfernen nach abgeschlossener Prüfung bleibt wirksam',h.getPro()===null&&h.locked()&&h.nodes.get('#pro_remove').style.display==='none');
  check('Normale Nutzerfolge erhält Firmendaten und Rechnungen',h.businessUnchanged());
}
{
  const h=harness();const before=JSON.stringify(h.getPro());h.start('   ');await flush();
  check('Leere Eingabe verändert vorhandene Freigabe nicht',JSON.stringify(h.getPro())===before&&h.requests.length===0&&h.timers.size===0);
  check('Leere Eingabe bleibt lokal und erhält Geschäftsdaten',h.businessUnchanged()&&h.messages.includes('Bitte Lizenzschlüssel eingeben'));
}

for(const phase of ['transport','inhalt']){
  const kinds=['valid','invalid','kaputt','fehler','frist',...(phase==='transport'?['http500']:[])];
  for(const kind of kinds){
    const label=phase+'/'+kind,h=harness(phase),old=h.start();await flush();
    check(label+': vorhandener Zugang bleibt bis zum Entfernen erhalten',h.getPro()?.key==='DEMO-BESTEHEND'&&h.attrs.get('data-pro')==='1');
    check(label+': Entfernen ist während Prüfung erreichbar',h.nodes.get('#pro_remove').style.display!=='none');
    h.remove();const removedStatus=h.status(),writes=h.writes.length;
    check(label+': Entfernen sperrt sofort und gibt Aktivierung frei',h.getPro()===null&&h.locked()&&!h.nodes.get('#pro_activate').disabled&&h.nodes.get('#pro_activate').textContent==='Freischalten');
    h.finish(old,kind);await flush();
    check(label+': alte Antwort stellt entfernten Schlüssel nicht wieder her',h.getPro()===null&&h.writes.length===writes);
    check(label+': alte Antwort überschreibt weder Status noch Eingabe',h.status()===removedStatus&&h.nodes.get('#pro_key').value==='DEMO-A');
    check(label+': alte Antwort erhält Finanzsperre und Entfernenzustand',h.locked()&&h.nodes.get('#pro_remove').style.display==='none');
    check(label+': eigene Frist bereinigt, keine automatische Wiederholung',h.timers.size===0&&h.requests.length===1&&(kind!=='frist'||old?.options.signal.aborted===true));
    check(label+': Geschäftsdaten bleiben bytegleich',h.businessUnchanged());
  }
}

// Nach Entfernen beginnt ausdrücklich eine neue Prüfung. Alte then/catch/finally
// dürfen weder deren Freigabe vorziehen noch ihren Knopf/Timer freigeben.
for(const phase of ['transport','inhalt'])for(const kind of ['valid','invalid','kaputt','fehler','frist']){
  const label='neue Prüfung/'+phase+'/'+kind,h=harness(phase),old=h.start();await flush();h.remove();
  const current=h.start('DEMO-B');await flush();const status=h.status(),writes=h.writes.length;
  check(label+': neuer manueller Versuch startet genau einen weiteren Abruf',!!current&&h.requests.length===2);
  h.finish(old,kind);await flush();
  check(label+': alte Antwort speichert keine Freigabe',h.getPro()===null&&h.writes.length===writes);
  check(label+': alte Antwort verändert aktuellen Status und Schlüssel nicht',h.status()===status&&h.nodes.get('#pro_key').value==='DEMO-B');
  check(label+': altes finally entsperrt aktuelle Prüfung nicht',h.nodes.get('#pro_activate').disabled&&h.nodes.get('#pro_activate').textContent==='Prüfe …');
  check(label+': altes finally bereinigt nur eigenen Timer',h.timers.size===1&&!!current&&h.timers.has(current.timer));
  check(label+': Finanzen bleiben vor neuer Bestätigung gesperrt',h.locked());
  h.finish(current);await flush();
  check(label+': nur neue Bestätigung speichert den neuen Schlüssel',h.getPro()?.ok===true&&h.getPro()?.key==='DEMO-B'&&h.attrs.get('data-pro')==='1');
  check(label+': Abschluss ohne Retry und mit unveränderten Geschäftsdaten',h.requests.length===2&&h.timers.size===0&&!h.nodes.get('#pro_activate').disabled&&h.businessUnchanged());
}

console.log(`${ok} ok, ${fehler} Fehler`);
process.exitCode=fehler?1:0;
