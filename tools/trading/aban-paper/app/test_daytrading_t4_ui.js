// Künstliche lokale Antworten; keine Browser-, Netzwerk- oder Brokeranmeldung.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const script=fs.readFileSync(new URL('./daytrading_t4_ui.js',import.meta.url),'utf8');
const failure='Lokale Vorbereitung nicht bestätigt. Server und Installation prüfen.';
const clone=value=>structuredClone(value);

function fixture(){
  return {
    broker:'plus500-futures',connected:false,ordersEnabled:false,runtimeReady:true,schemaReady:false,
    offlineReaderReady:false,checkedAt:Date.now(),status:'Laufzeit vorbereitet · nicht verbunden',
    packages:{websockets:'16.1.1',protobuf:'7.36.2'},nextSteps:['Simulatorzugang fehlt.'],
    checks:[
      {id:'runtime',label:'Lokale Laufzeit',state:'ok',detail:'Lokaler Test bestanden.'},
      {id:'schema',label:'T4-Nachrichtendateien',state:'missing',detail:'Nicht eingebunden.'},
      {id:'access',label:'Simulatorzugang',state:'unknown',detail:'Ohne Anmeldung nicht überprüft.'}
    ]
  };
}

function missing(platform,setupMode='local'){
  return {...fixture(),platform,setupMode,runtimeReady:false,packages:{},status:'Vorbereitung erforderlich',
    runtimeDetail:'Lokale Python-Umgebung fehlt.'};
}

function harness(initial=fixture(),withHelp=true){
  class Element{
    constructor(tag='div'){this.tagName=tag;this.children=[];this.dataset={};this.disabled=false;this.value='';}
    set textContent(value){assert.equal(typeof value,'string');this.value=value;this.children=[];}
    get textContent(){return this.value+this.children.map(child=>child.textContent).join('');}
    set innerHTML(_value){assert.fail('HTML-Ausgabe ist nicht zulässig.');}
    replaceChildren(...children){this.value='';this.children=children;}
    append(...children){this.children.push(...children);}
    addEventListener(name,callback){assert.equal(name,'click');this.click=callback;}
  }
  const nodes=new Map();
  const el=id=>{if(!nodes.has(id))nodes.set(id,new Element());return nodes.get(id);};
  const help=new Element('details');help.textContent='Vorhandene Hilfe: broker-vorbereiten.bat und broker-reparieren.bat';
  let response=initial,error=null,ok=true;
  const calls=[];
  const context={document:{getElementById:el,createElement:tag=>new Element(tag),querySelector:selector=>{
    assert.equal(selector,'#plus500-setup .t4-help');return withHelp?help:null;
  }},AbortSignal,Date,fetch:async(url,options)=>{
    calls.push({url,options});if(error)throw error;return {ok,json:async()=>clone(response)};
  }};
  vm.runInNewContext(script,context);
  return {el,help,calls,click:()=>el('t4-check').click(),respond:value=>{response=value;error=null;ok=true;},
    reject:value=>{error=value;},httpFailure:()=>{ok=false;}};
}

function assertFailed(ui){
  assert.equal(ui.el('t4-status').textContent,failure);
  for(const id of ['t4-packages','t4-checked','t4-checks','t4-steps'])assert.equal(ui.el(id).textContent,'',id);
  assert.equal(ui.el('t4-check').disabled,false);
}

test('Prüfung erfolgt nur auf Knopfdruck und verwendet ausschließlich den lokalen Endpunkt',async()=>{
  const ui=harness();assert.equal(ui.calls.length,0);
  await ui.click();assert.equal(ui.calls.length,1);
  assert.equal(ui.calls[0].url,'/api/plus500/setup');assert.equal(ui.calls[0].options.cache,'no-store');
  assert.match(ui.el('t4-packages').textContent,/16\.1\.1.*7\.36\.2/);
  assert.match(ui.el('t4-checked').textContent,/keine Brokeranmeldung/);
  assert.equal(ui.el('t4-checks').children.length,3);
  assert.equal(ui.el('t4-check').disabled,false);
});

test('Windows zeigt die passenden Starter und die Reparaturhilfe',async()=>{
  const ui=harness(missing('windows'));await ui.click();
  assert.match(ui.el('t4-packages').textContent,/broker-vorbereiten\.bat/);
  assert.match(ui.help.textContent,/broker-reparieren\.bat/);
});

test('Hetzner zeigt den Serverstarter und entfernt Windows-BAT aus der vorhandenen Hilfe',async()=>{
  const ui=harness(missing('linux','server'));await ui.click();
  assert.match(ui.el('t4-packages').textContent,/Hetzner-Server PLUS500-VORBEREITEN\.sh/);
  assert.match(ui.help.textContent,/PLUS500-VORBEREITEN\.sh/);
  assert.doesNotMatch(ui.el('t4-packages').textContent+ui.help.textContent,/\.bat/);
  assert.match(ui.help.textContent,/keine Brokerverbindung/);
});

test('Auch eine fertige Serverlaufzeit ersetzt die falsche statische Hilfe',async()=>{
  const ui=harness({...fixture(),platform:'linux',setupMode:'server'});await ui.click();
  assert.match(ui.help.textContent,/PLUS500-VORBEREITEN\.sh/);assert.doesNotMatch(ui.help.textContent,/\.bat/);
});

test('Lokales Linux zeigt Python-Einrichtung und Reparatur',async()=>{
  const ui=harness(missing('linux'));await ui.click();
  assert.match(ui.el('t4-packages').textContent,/python3 -B t4_vorbereiten\.py --installieren/);
  assert.match(ui.help.textContent,/python3 -B t4_vorbereiten\.py --reparieren/);
  assert.doesNotMatch(ui.help.textContent,/\.bat/);
});

test('Alte API bleibt kompatibel und gibt eine plattformneutrale Einrichtungsanweisung',async()=>{
  const data=missing('linux');delete data.platform;delete data.setupMode;
  const ui=harness(data);await ui.click();
  assert.match(ui.el('t4-packages').textContent,/Rechner ausführen, auf dem dieser Dienst läuft/);
  assert.doesNotMatch(ui.el('t4-packages').textContent,/\.bat/);
  assert.match(ui.help.textContent,/broker-reparieren\.bat/);
});

test('Andere lokale Plattform bleibt neutral und fehlender Hilfsbereich ist zulässig',async()=>{
  const ui=harness(missing('other'),false);await ui.click();
  assert.match(ui.el('t4-packages').textContent,/Rechner ausführen, auf dem dieser Dienst läuft/);
  assert.notEqual(ui.el('t4-status').textContent,failure);
});

test('Beschädigte oder widersprüchliche Berichte entfernen zuvor sichtbare Ergebnisse',async()=>{
  const variants=[
    null,{}, {...fixture(),checks:null},{...fixture(),checks:[null]},
    {...fixture(),checks:[...fixture().checks,fixture().checks[0]]},
    {...fixture(),checks:fixture().checks.map(item=>({...item,state:'beliebig'}))},
    {...fixture(),checks:fixture().checks.slice(1)},
    {...fixture(),packages:null},{...fixture(),packages:[]},{...fixture(),packages:undefined},
    {...fixture(),packages:{websockets:'16.1.1'}},{...fixture(),packages:{websockets:'16.1.1',protobuf:'7.36.2',PRIVATE:'SECRET'}},
    {...fixture(),packages:{websockets:'<img>',protobuf:'7.36.2'}},
    {...fixture(),runtimeReady:'true'},{...fixture(),schemaReady:undefined},{...fixture(),offlineReaderReady:null},
    {...fixture(),runtimeReady:false,schemaReady:true,packages:{}},{...fixture(),offlineReaderReady:true},
    {...fixture(),connected:true},{...fixture(),ordersEnabled:true},{...fixture(),certified:true},
    {...fixture(),apiVersion:1},{...fixture(),environment:'live'},
    {...fixture(),checkedAt:NaN},{...fixture(),checkedAt:0},{...fixture(),checkedAt:8640000000000001},
    {...fixture(),status:undefined},{...fixture(),nextSteps:[null]},{...fixture(),nextSteps:[]},
    {...fixture(),platform:'linux'},{...fixture(),setupMode:'local'},
    {...fixture(),platform:'windows',setupMode:'server'},{...fixture(),platform:'unknown',setupMode:'local'},
    {...fixture(),setupHint:{command:'PRIVATE'}},{...fixture(),runtimeDetail:'invalid\u0000text'}
  ];
  for(const value of variants){
    const ui=harness();await ui.click();assert.notEqual(ui.el('t4-packages').textContent,'');
    ui.respond(value);await ui.click();assertFailed(ui);
  }
});

test('HTML-artiger Text bleibt Text; fremde Setupanweisungen werden nicht übernommen',async()=>{
  const markup='<img src=x onerror="PRIVATE()">';
  const data=missing('linux','server');data.status=markup;data.checks[0].detail=markup;data.nextSteps=[markup];
  data.setupHint='PRIVATE: beliebigen fremden Code ausführen';
  const ui=harness(data);await ui.click();
  assert.equal(ui.el('t4-status').textContent,markup);
  assert.match(ui.el('t4-checks').textContent,/<img/);assert.equal(ui.el('t4-steps').textContent,markup);
  assert.doesNotMatch(ui.el('t4-packages').textContent+ui.help.textContent,/PRIVATE/);
});

test('HTTP- und Transportfehler geben keine Rohfehler aus und reaktivieren den Button',async()=>{
  const ui=harness();await ui.click();ui.httpFailure();await ui.click();assertFailed(ui);
  ui.respond(fixture());await ui.click();ui.reject(new Error('PRIVATE transport details'));
  await ui.click();assertFailed(ui);
});
