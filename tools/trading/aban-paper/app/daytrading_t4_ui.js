// Reine lokale Installationsprüfung: kein Login und keine Brokerverbindung.
const el=id=>document.getElementById(id);
const record=value=>value!==null&&typeof value==='object'&&!Array.isArray(value);
const text=(value,max=1600)=>typeof value==='string'&&value.trim().length>0&&value.length<=max&&!/[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/.test(value);
const checkStates={ok:'Geprüft',missing:'Fehlt',error:'Prüfung fehlgeschlagen',unknown:'Nicht bestätigt'};
const packageNames=new Set(['websockets','protobuf','grpcio-tools','grpcio','setuptools','typing_extensions']);

function preparationHint(data){
  if(data.platform===undefined&&data.setupMode===undefined){
    return 'Passende Vorbereitung auf dem Rechner ausführen, auf dem dieser Dienst läuft.';
  }
  if(!['linux','windows','other'].includes(data.platform)||!['server','local'].includes(data.setupMode)||
      (data.setupMode==='server'&&data.platform!=='linux'))throw Error();
  if(data.setupMode==='server')return 'Auf dem Hetzner-Server PLUS500-VORBEREITEN.sh ausführen. Dies installiert nur die lokale Laufzeit; keine Brokeranmeldung.';
  if(data.platform==='windows')return 'Im Projektordner broker-vorbereiten.bat starten.';
  if(data.platform==='linux')return 'Im Projektordner python3 -B t4_vorbereiten.py --installieren ausführen.';
  return 'Passende Vorbereitung auf dem Rechner ausführen, auf dem dieser Dienst läuft.';
}

function validatePreparation(data){
  if(!record(data)||data.broker!=='plus500-futures'||data.connected!==false||data.ordersEnabled!==false||
      (data.apiVersion!==undefined&&data.apiVersion!==2)||(data.environment!==undefined&&data.environment!=='simulator')||
      (data.certified!==undefined&&data.certified!==false)||
      ['runtimeReady','schemaReady','offlineReaderReady'].some(key=>typeof data[key]!=='boolean')||
      (data.schemaReady&&!data.runtimeReady)||(data.offlineReaderReady&&!data.schemaReady)||
      !Number.isFinite(data.checkedAt)||data.checkedAt<=0||data.checkedAt>8640000000000000||
      !text(data.status,600)||!record(data.packages)||
      !Array.isArray(data.checks)||data.checks.length<1||data.checks.length>16||
      !Array.isArray(data.nextSteps)||data.nextSteps.length<1||data.nextSteps.length>16||
      data.nextSteps.some(step=>!text(step))||
      (data.runtimeDetail!==undefined&&!text(data.runtimeDetail))||
      (data.setupHint!==undefined&&!text(data.setupHint)))throw Error();
  const ids=new Set();
  for(const check of data.checks){
    if(!record(check)||!['runtime','schema','reader','access','adapter','live'].includes(check.id)||ids.has(check.id)||
        !Object.hasOwn(checkStates,check.state)||!text(check.label,300)||!text(check.detail))throw Error();
    ids.add(check.id);
  }
  if(!ids.has('runtime')||!ids.has('schema')||!ids.has('access'))throw Error();
  const packages=Object.entries(data.packages);
  if(packages.some(([name,version])=>!packageNames.has(name)||typeof version!=='string'||
      version.length>40||!/^\d+(?:\.\d+)+(?:[A-Za-z0-9.+-]*)?$/.test(version))||
      (data.runtimeReady&&(!Object.hasOwn(data.packages,'websockets')||!Object.hasOwn(data.packages,'protobuf')))||
      (!data.runtimeReady&&packages.length!==0))throw Error();
  return preparationHint(data);
}

function clearPreparation(){
  el('t4-packages').textContent='';el('t4-checked').textContent='';el('t4-checks').replaceChildren();el('t4-steps').replaceChildren();
}

function updateHelp(data,hint){
  if(data.platform===undefined&&data.setupMode===undefined)return;
  const help=document.querySelector?.('#plus500-setup .t4-help');
  if(!help)return;
  const summary=document.createElement('summary');summary.textContent='Einrichten oder lokale Pakete reparieren';
  const instructions=[hint,'Eine bereits geprüfte Installation benötigt keinen neuen Paketdownload.'];
  if(data.setupMode==='local'&&data.platform==='linux')instructions.push('Bei beschädigten Paketen im Projektordner python3 -B t4_vorbereiten.py --reparieren ausführen.');
  if(data.setupMode==='local'&&data.platform==='windows')instructions.push('Bei beschädigten Paketen broker-reparieren.bat im Projektordner starten.');
  instructions.push('Die Vorbereitung beschafft keinen T4-Zugang und stellt keine Brokerverbindung her.');
  help.replaceChildren(summary,...instructions.map(value=>{
    const paragraph=document.createElement('p');paragraph.className='mut';paragraph.textContent=value;return paragraph;
  }));
}

el('t4-check').addEventListener('click',async()=>{
  el('t4-check').disabled=true;
  el('t4-status').textContent='Lokale Laufzeit wird geprüft …';
  clearPreparation();
  try{
    const response=await fetch('/api/plus500/setup',{cache:'no-store',signal:AbortSignal.timeout(25000)});
    if(!response.ok)throw Error();
    const data=await response.json();
    const hint=validatePreparation(data);
    updateHelp(data,hint);
    el('t4-status').textContent=data.status;
    el('t4-checked').textContent='Lokale Prüfung: '+new Date(data.checkedAt).toLocaleString('de-DE',{timeZone:'Europe/Zurich'})+' · keine Brokeranmeldung durchgeführt.';
    el('t4-checks').replaceChildren(...data.checks.map(check=>{
      const row=document.createElement('li'),title=document.createElement('strong'),state=document.createElement('span'),detail=document.createElement('p');
      row.dataset.state=check.state;
      title.textContent=check.label;
      state.textContent=checkStates[check.state];
      detail.textContent=check.detail;row.append(title,state,detail);return row;
    }));
    el('t4-packages').textContent=data.runtimeReady ? 'Lokal geprüft: '+Object.entries(data.packages).map(([name,version])=>name+' '+version).join(' · ')+(data.schemaReady?' · T4-v2-Nachrichtendateien lokal geprüft. '+(data.offlineReaderReady?'Nachrichtenparser offline geprüft. ':'')+'Simulatorzugang und Netzwerktransport sind weiter offen.':'. Offizielle T4-Nachrichtendateien und Kontozugang fehlen noch.') : (data.runtimeDetail||'Lokale Vorbereitung fehlt.')+' '+hint;
    el('t4-steps').replaceChildren(...data.nextSteps.map(text=>{const item=document.createElement('li');item.textContent=text;return item;}));
  }catch{clearPreparation();el('t4-status').textContent='Lokale Vorbereitung nicht bestätigt. Server und Installation prüfen.';}
  finally{el('t4-check').disabled=false;}
});
