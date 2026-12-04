// Firmenwissen während eines Entwurfs: Originalhandler, nur synthetische KV-/Modellattrappen.
// Gegenprobe: HELFER_RUN_QUELLE=/pfad/helfer-run-vorher.js node functions/_helfer_profil.test.mjs
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import path from 'node:path';
import { pathToFileURL, fileURLToPath } from 'node:url';

const hier = path.dirname(fileURLToPath(import.meta.url));
const temp = mkdtempSync(path.join(tmpdir(), 'helfer-profil-'));
const H = await import(pathToFileURL(path.join(hier, '_helfer.mjs')).href);
async function laden(name) {
  const quelle = name === 'helfer-run' && process.env.HELFER_RUN_QUELLE
    ? process.env.HELFER_RUN_QUELLE : path.join(hier, 'api', name + '.js');
  const code = readFileSync(quelle, 'utf8').replace('"../_helfer.mjs"', JSON.stringify(pathToFileURL(path.join(hier, '_helfer.mjs')).href));
  const ziel = path.join(temp, name + '.mjs');
  writeFileSync(ziel, code);
  return import(pathToFileURL(ziel).href);
}
const [entwurf, profil, loeschen] = await Promise.all(['helfer-run', 'helfer-profil', 'helfer-loeschen'].map(laden));
let gut = 0, fehler = 0, laufzeitfehler = 0, modellaufrufe = 0;
function gleich(ist, soll, text) {
  try { assert.deepEqual(ist, soll, text); gut++; }
  catch { fehler++; console.error('FEHLER: ' + text); }
}
const schluessel = 'kh_' + 'synthetisch'.repeat(4);
const vorher = { firma: 'Testbetrieb Alt', branche: 'Handwerk', ort: 'Testort', ton: 'freundlich', leistungen: 'Alte Leistung', oeffnungszeiten: 'Samstag geschlossen', regeln: 'Alte Firmenregel', gruss: 'Freundliche Grüsse', sprache: 'de' };
const nachher = { firma: 'Testbetrieb Neu', branche: 'Reparatur', ort: 'Neuer Testort', ton: 'sachlich', leistungen: 'Neue Leistung', oeffnungszeiten: 'Samstag nach Vereinbarung', regeln: 'Neue Firmenregel', gruss: 'Beste Grüsse', sprache: 'fr' };
const eingabe = { aufgabe: 'mail', text: 'Kann ich einen Termin am Samstag vereinbaren?' };
const antwort = () => new Response(JSON.stringify({ content: [{ type: 'text', text: 'Synthetischer Entwurf zur manuellen Prüfung.' }], stop_reason: 'end_turn' }));
const vertagt = () => { let resolve; const promise = new Promise(r => { resolve = r; }); return { promise, resolve }; };
let modell;
const fetchVorher = globalThis.fetch;
// Jeder Netzweg wird abgefangen. Kein Stripe-, Telegram- oder echter Modellaufruf erlaubt.
globalThis.fetch = async (url, optionen) => {
  assert.equal(String(url), 'https://api.anthropic.com/v1/messages', 'unerwarteter Netzweg');
  modellaufrufe++;
  return modell(JSON.parse(optionen.body));
};
async function fall() {
  const daten = new Map(), prompts = [];
  const konto = { kunde: 'cus_synthetisch', abo: 'sub_synthetisch', plan: 'starter', status: 'active', aboStand: Date.now(), profil: vorher, nutzung: { monat: H.monat(), n: 0 }, tokHash: await H.sha(schluessel), zusatz: 'Erhalten' };
  daten.set('acc:' + konto.kunde, JSON.stringify(konto));
  daten.set('tok:' + konto.tokHash, konto.kunde);
  const kv = { get: async k => daten.get(k) ?? null, put: async (k, v) => { daten.set(k, String(v)); }, delete: async k => { daten.delete(k); } };
  const env = { HELFER_KV: kv, STRIPE_API_KEY: 'sk_synthetisch_ungueltig', ANTHROPIC_API_KEY: 'synthetisch_ungueltig' };
  const lesen = () => { const roh = daten.get('acc:' + konto.kunde); return roh ? JSON.parse(roh) : null; };
  async function aufruf(handler, body, key = schluessel, methode = 'POST') {
    const request = new Request('https://test.invalid/api/helfer', { method: methode, headers: { Authorization: 'Bearer ' + key, 'Content-Type': 'application/json' }, ...(methode === 'POST' ? { body: JSON.stringify(body) } : {}) });
    const r = await handler({ request, env });
    return { status: r.status, body: await r.json() };
  }
  async function warten() {
    const gestartet = vertagt(), fertig = vertagt();
    modell = async p => { prompts.push(p); gestartet.resolve(); return fertig.promise; };
    const lauf = aufruf(entwurf.onRequestPost, eingabe);
    let timer;
    try { await Promise.race([gestartet.promise, lauf.then(() => { throw new Error('Kein Modell erreicht'); }), new Promise((_, reject) => { timer = setTimeout(() => reject(new Error('Modellattrappe nicht erreicht')), 1000); })]); }
    finally { clearTimeout(timer); }
    return { lauf, freigeben: (r = antwort()) => fertig.resolve(r) };
  }
  return { env, daten, konto, lesen, aufruf, warten, prompts };
}
async function pruefung(name, fn) {
  try { await fn(); }
  catch (e) { laufzeitfehler++; console.error('LAUFZEITFEHLER ' + name + ': ' + e.message); }
}

try {
  await pruefung('ohne Profilspeicherung', async () => {
    const s = await fall(), w = await s.warten(); w.freigeben();
    const r = await w.lauf;
    gleich(r.status, 200, 'normaler Entwurf erfolgreich');
    gleich(r.body.genutzt, 1, 'normaler Entwurf einmal gezählt');
    gleich(s.lesen(), { ...s.konto, nutzung: { monat: H.monat(), n: 1 } }, 'normaler Kontostand vollständig erhalten');
  });

  await pruefung('gespeichertes Firmenwissen', async () => {
    const s = await fall(), w = await s.warten();
    const gespeichert = await s.aufruf(profil.onRequestPost, { profil: nachher });
    const nachSpeicherung = s.lesen();
    gleich(gespeichert.status, 200, 'Profilspeicherung während Entwurf erfolgreich');
    gleich(nachSpeicherung.profil, nachher, 'alle Firmenfelder vor Antwort tatsächlich gespeichert');
    gleich(s.prompts[0].system.includes(vorher.regeln), true, 'laufender Entwurf nutzt seinen ursprünglichen Profilstand');
    w.freigeben();
    const r = await w.lauf;
    gleich(r.status, 200, 'Entwurf nach Profilspeicherung erfolgreich');
    gleich(r.body.genutzt, 1, 'Entwurf nach Profilspeicherung einmal gezählt');
    gleich(s.lesen(), { ...nachSpeicherung, nutzung: { monat: H.monat(), n: 1 } }, 'Entwurf verändert nur aktuelle Nutzung');
    const geladen = await s.aufruf(profil.onRequestGet, undefined, schluessel, 'GET');
    gleich(geladen.status, 200, 'Profil erneut lesbar');
    for (const feld of Object.keys(nachher)) gleich(geladen.body.profil[feld], nachher[feld], 'gespeichertes Firmenfeld bleibt: ' + feld);
    const zweiter = await s.warten(); zweiter.freigeben();
    gleich((await zweiter.lauf).body.genutzt, 2, 'nächster manueller Entwurf zählt weiter');
    gleich(s.prompts[1].system.includes(nachher.regeln), true, 'nächster Entwurf verwendet neue Regel');
    gleich(s.prompts[1].system.includes(nachher.firma), true, 'nächster Entwurf verwendet neue Firma');
    gleich(s.prompts[1].system.includes(vorher.regeln), false, 'alte Regel bleibt nicht im Folgeprompt');
  });

  await pruefung('mehrfaches Speichern', async () => {
    const s = await fall(), w = await s.warten();
    gleich((await s.aufruf(profil.onRequestPost, { profil: nachher })).status, 200, 'erste neue Profilfassung gespeichert');
    const letzte = { ...nachher, regeln: 'Letzte manuell gespeicherte Regel' };
    gleich((await s.aufruf(profil.onRequestPost, { profil: letzte })).status, 200, 'zweite neue Profilfassung gespeichert');
    w.freigeben(); gleich((await w.lauf).status, 200, 'Entwurf nach zwei Speicherungen erfolgreich');
    gleich(s.lesen().profil, letzte, 'letzte abgeschlossene Speicherung bleibt erhalten');
    const nachAbschluss = { ...letzte, gruss: 'Gruss nach Entwurf' };
    gleich((await s.aufruf(profil.onRequestPost, { profil: nachAbschluss })).status, 200, 'Speichern nach Entwurf weiter möglich');
    gleich(s.lesen().profil, nachAbschluss, 'neue Speicherung nach Entwurf bleibt erhalten');
    gleich(s.lesen().nutzung.n, 1, 'Profilspeicherung zählt keinen Entwurf');
  });

  for (const [name, response, status] of [['Modellfehler', () => new Response('{}', { status: 500 }), 503], ['leere Antwort', () => new Response('{"content":[]}'), 503]]) {
    await pruefung(name, async () => {
      const s = await fall(), w = await s.warten();
      gleich((await s.aufruf(profil.onRequestPost, { profil: nachher })).status, 200, name + ': Profil gespeichert');
      const gespeichert = s.lesen(); w.freigeben(response());
      const r = await w.lauf;
      gleich(r.status, status, name + ': Fehler sichtbar');
      gleich(r.body.ok, false, name + ': kein Erfolgsversprechen');
      gleich(s.lesen(), gespeichert, name + ': Konto und Profil unverändert, kein Verbrauch');
    });
  }

  await pruefung('aktuelle Nutzung', async () => {
    const s = await fall(), w = await s.warten();
    const frisch = s.lesen(); frisch.nutzung.n = 7;
    await H.kontoSchreiben(s.env, frisch);
    w.freigeben(); gleich((await w.lauf).body.genutzt, 8, 'inzwischen gespeicherte Nutzung wird weitergezählt');
    gleich(s.lesen().nutzung.n, 8, 'kein Rücksetzen auf alten Verbrauch');
  });

  for (const nutzung of [undefined, { monat: '2000-01', n: 99 }]) {
    await pruefung('neuer Nutzungsmonat', async () => {
      const s = await fall(), k = s.lesen(); k.nutzung = nutzung; await H.kontoSchreiben(s.env, k);
      const w = await s.warten(); w.freigeben();
      gleich((await w.lauf).body.genutzt, 1, 'fehlende oder alte Monatsnutzung startet bei eins');
      gleich(s.lesen().nutzung, { monat: H.monat(), n: 1 }, 'aktueller Nutzungsmonat gespeichert');
    });
  }

  await pruefung('Zugang während Entwurf erneuert', async () => {
    const s = await fall(), w = await s.warten();
    const neuerKey = await H.schluesselSetzen(s.env, s.lesen());
    const gespeichert = s.lesen(); w.freigeben();
    const r = await w.lauf;
    gleich(r.status, 401, 'erneuerter Zugang verwirft alte Entwurfsanfrage');
    gleich(r.body.anmelden, true, 'erneute Anmeldung sichtbar erforderlich');
    gleich(s.lesen(), gespeichert, 'neuer Zugang und Konto bleiben unberührt');
    gleich(await s.env.HELFER_KV.get('tok:' + s.konto.tokHash), null, 'alter Zugang bleibt entfernt');
    gleich((await s.aufruf(profil.onRequestGet, undefined, neuerKey, 'GET')).status, 200, 'neuer Zugang funktioniert weiter');
  });

  for (const wechsel of ['Tokenhash', 'Kundenzuordnung']) {
    await pruefung(wechsel + ' während Entwurf geändert', async () => {
      const s = await fall(), w = await s.warten(), k = s.lesen();
      if (wechsel === 'Tokenhash') k.tokHash = 'neuer_synthetischer_hash';
      else {
        k.kunde = 'cus_anderer_synthetischer_betrieb';
        await s.env.HELFER_KV.put('tok:' + s.konto.tokHash, k.kunde);
      }
      await H.kontoSchreiben(s.env, k);
      const gespeichert = [...s.daten]; w.freigeben();
      const r = await w.lauf;
      gleich(r.status, 401, wechsel + ': alte Anfrage abgewiesen');
      gleich(r.body.anmelden, true, wechsel + ': erneute Anmeldung erforderlich');
      gleich([...s.daten], gespeichert, wechsel + ': kein Schreibzugriff auf geänderte Zuordnung');
    });
  }

  await pruefung('Konto während Entwurf gelöscht', async () => {
    const s = await fall(), w = await s.warten();
    gleich((await s.aufruf(loeschen.onRequestPost, {})).status, 200, 'Löschen während Entwurf erfolgreich');
    w.freigeben(); const r = await w.lauf;
    gleich(r.status, 401, 'gelöschtes Konto erhält keine alte Erfolgsantwort');
    gleich(s.lesen(), null, 'Entwurf legt gelöschtes Konto nicht wieder an');
    gleich(s.daten.size, 0, 'Konto und Token bleiben gelöscht');
  });
  // Abo-Prüfung vor dem Modell: echte Handler mit wartenden lokalen Stripe-Antworten.
  {
    const H=await import(pathToFileURL(path.join(hier, '_helfer.mjs')).href);
    async function route(name){const source=readFileSync(path.join(hier, 'api', name+'.js'),'utf8').replace('"../_helfer.mjs"',JSON.stringify(pathToFileURL(path.join(hier, '_helfer.mjs')).href));return import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));}
    const [profil,run,verlauf]=await Promise.all(['helfer-profil','helfer-run','helfer-verlauf'].map(route));
    const KEY='kh_'+'synthetisch'.repeat(4),KEY2='kh_'+'neuersynthetisch'.repeat(3);
    const defer=()=>{let resolve,reject;const promise=new Promise((r,j)=>{resolve=r;reject=j;});return{promise,resolve,reject}};
    let checks=[],cases=[],runtimeErrors=[],active;
    const originalFetch=globalThis.fetch;
    globalThis.fetch=async(url,options)=>{
     const s=active;const u=String(url);s.urls.push(u);
     if(u==='https://api.stripe.com/v1/subscriptions/sub_nur_demo'){
      s.stripeCalls++;assert.equal(options.headers.Authorization,'Bearer sk_nur_demo');s.reached.resolve();return s.stripeReply.promise;
     }
     if(u==='https://api.anthropic.com/v1/messages'){
      s.modelCalls++;s.prompts.push(JSON.parse(options.body));
      return new Response(JSON.stringify({content:[{type:'text',text:'Nur synthetischer Ergebnistext.'}],stop_reason:'end_turn'}));
     }
     throw new Error('Unerwarteter Netzweg blockiert: '+u);
    };
    function eq(actual,expected,name){let passed;try{assert.deepEqual(actual,expected);passed=true;}catch{passed=false;}checks.push({case:active.name,name,passed,...(!passed?{actual,expected}:{})});}
    async function fixture(name,{fresh=false,tooOld=false}={}){
     const initial={kunde:'cus_nur_demo',abo:'sub_nur_demo',plan:'starter',status:'active',aboStand:Date.now()-(fresh?1000:tooOld?30*3600000:7200000),tokHash:await H.sha(KEY),profil:{firma:'Firma Alt',leistungen:'Alte Leistung'},bausteine:[{titel:'Alt',text:'Alter Text.'}],verlaufSync:true,nutzung:{monat:H.monat(),n:7},zusatz:{behalten:true}};
     const data=new Map([['acc:'+initial.kunde,JSON.stringify(initial)],['tok:'+initial.tokHash,initial.kunde],['verl:'+initial.kunde,'[]']]);
     const s={name,initial,data,stripeCalls:0,modelCalls:0,prompts:[],urls:[],writes:[],reached:defer(),stripeReply:defer()};
     s.env={STRIPE_API_KEY:'sk_nur_demo',ANTHROPIC_API_KEY:'nur_synthetisch',HELFER_KV:{get:async key=>data.get(key)??null,put:async(key,v)=>{s.writes.push({op:'put',key});data.set(key,String(v));},delete:async key=>{s.writes.push({op:'delete',key});data.delete(key)}}};
     s.read=()=>{const raw=data.get('acc:'+initial.kunde);return raw?JSON.parse(raw):null;};
     s.call=async(handler,body,method='POST',key=KEY)=>{const request=new Request('https://offline.invalid/api/helfer',{method,headers:{Authorization:'Bearer '+key,'content-type':'application/json'},...(method==='POST'?{body:JSON.stringify(body)}:{})});const r=await handler({request,env:s.env});return{status:r.status,body:await r.json()};};
     s.handler=kind=>kind==='GET'?s.call(profil.onRequestGet,null,'GET'):s.call(run.onRequestPost,{aufgabe:'mail',text:'Haben Sie am Samstag einen Termin frei?'});
     active=s;return s;
    }
    async function waitStripe(s,pending){let timer;try{await Promise.race([s.reached.promise,pending.then(()=>{throw Error('Handler endete vor synthetischem Stripe-Aufruf');}),new Promise((_,reject)=>{timer=setTimeout(()=>reject(Error('Stripe nicht erreicht')),1000);})]);}finally{clearTimeout(timer);}}
    function stripe(s,status=200,net=false){if(net){s.stripeReply.reject(Error('Nur synthetischer Netzfehler'));return;}s.stripeReply.resolve(new Response(JSON.stringify(status===200?{id:s.initial.abo,status:'active',items:{data:[{price:{lookup_key:'ki_helfer_pro_monat'}}]}}:{}),{status}));}
    async function edit(s){
     const a=await s.call(profil.onRequestPost,{profil:{firma:'Firma Neu',leistungen:'NEUE bestätigte Leistung',regeln:'Keine erfundenen Preise.'}});eq(a.status,200,'Profil-POST bestätigt');
     const b=await s.call(profil.onRequestPost,{bausteine:[{titel:'Neu',text:'Neuer bestätigter Text.'}]});eq(b.status,200,'Bausteine-POST bestätigt');
     const c=await s.call(verlauf.onRequestPost,{sync:false});eq(c.status,200,'Sync-POST bestätigt');
     // Der neuere Nutzungsstand ist eine synthetische fixture einer bereits abgeschlossenen zweiten Anfrage.
     const current=s.read();current.nutzung.n=11;current.zusatz={behalten:'neuer Wert'};await H.kontoSchreiben(s.env,current);return s.read();
    }
    async function probe(name,fn){try{await fn();cases.push({name,runtimeError:false});}catch(e){runtimeErrors.push({name,error:e.stack});cases.push({name,runtimeError:true});}}
    try{
     for(const kind of ['GET','RUN'])for(const code of [200,401,404,500,'netz'])await probe(`${kind}/erhalt/${code}`,async()=>{
      const s=await fixture(`${kind}/erhalt/${code}`);const pending=s.handler(kind);await waitStripe(s,pending);const saved=await edit(s);stripe(s,typeof code==='number'?code:500,code==='netz');const r=await pending,after=s.read();
      const permitted=code!==404;eq(r.status,kind==='GET'||permitted?200:402,'Ablaufstatus konkret');eq(s.stripeCalls,1,'genau ein synthetischer Stripe-Aufruf');eq(s.modelCalls,kind==='RUN'&&permitted?1:0,'Modellattrappe nur bei erlaubtem Lauf');
      eq(after.profil,saved.profil,'neues Firmenwissen erhalten');eq(after.bausteine,saved.bausteine,'neue Bausteine erhalten');eq(after.verlaufSync,false,'neue Sync-Einstellung erhalten');eq(after.zusatz,saved.zusatz,'unbekannte aktuelle Kontofelder erhalten');eq(after.tokHash,saved.tokHash,'Zugangshash erhalten');
      eq(after.nutzung.n,saved.nutzung.n+(kind==='RUN'&&permitted?1:0),'aktueller Nutzungsstand statt altem Zähler');eq(after.status,code===404?'canceled':'active','konkreter bestätigter oder zwischengespeicherter Status');
      if(code===200||code===404){eq(after.aboStand>s.initial.aboStand,true,'Statusmesszeit aktualisiert');if(code===200)eq(after.plan,'pro','bestätigter Pro-Plan übernommen');}
      else{eq(after.aboStand,s.initial.aboStand,'Fehler erzeugt keine neue Statusmesszeit');eq(after.plan,'starter','Fehler erzeugt kein Upgrade');}
      if(kind==='GET'){eq(r.body.profil,saved.profil,'GET antwortet mit aktuellem Firmenwissen');eq(r.body.bausteine,saved.bausteine,'GET antwortet mit aktuellen Bausteinen');eq(r.body.genutzt,saved.nutzung.n,'GET antwortet mit aktueller Nutzung');eq(r.body.aktiv,permitted,'GET meldet konkrete Aktivität');}
      if(kind==='RUN'&&permitted){eq(s.prompts[0].system.includes('NEUE bestätigte Leistung'),true,'Modellattrappe verwendet frisches Firmenwissen');eq(r.body.genutzt,12,'Antwort nennt aktuellen Nutzungsstand');}
     });
     for(const kind of ['GET','RUN'])for(const change of ['geloescht','token','abo','zuordnung','mapping-entfernt'])await probe(`${kind}/identitaet/${change}`,async()=>{
      const s=await fixture(`${kind}/identitaet/${change}`);const pending=s.handler(kind);await waitStripe(s,pending);
      if(change==='geloescht'){await s.env.HELFER_KV.delete('acc:'+s.initial.kunde);await s.env.HELFER_KV.delete('tok:'+s.initial.tokHash);}
      else if(change==='zuordnung') await s.env.HELFER_KV.put('tok:'+s.initial.tokHash,'cus_anderer_demobetrieb');
      else if(change==='mapping-entfernt') await s.env.HELFER_KV.delete('tok:'+s.initial.tokHash);
      else{const k=s.read();if(change==='token'){await s.env.HELFER_KV.delete('tok:'+k.tokHash);k.tokHash=await H.sha(KEY2);await s.env.HELFER_KV.put('tok:'+k.tokHash,k.kunde);}else k.abo='sub_neu_synthetisch';await H.kontoSchreiben(s.env,k);}
      const expected=s.read(),writes=s.writes.length;stripe(s);const r=await pending;
      eq(r.status,401,'Identitätswechsel abgewiesen');eq(r.body.anmelden,true,'erneute Anmeldung verlangt');eq(s.read(),expected,'aktuelles oder gelöschtes Konto unverändert');eq(s.writes.length,writes,'nach Identitätswechsel kein Schreiben');eq(s.modelCalls,0,'nach Identitätswechsel keine Modellattrappe');eq(s.stripeCalls,1,'keine zweite Stripe-Abfrage');
     });
     await probe('RUN/aktuelles Kontingent erreicht',async()=>{
      const s=await fixture('RUN/aktuelles Kontingent erreicht');const pending=s.handler('RUN');await waitStripe(s,pending);
      const saved=s.read();saved.nutzung.n=100;await H.kontoSchreiben(s.env,saved);
      stripe(s,500);const before=s.writes.length;const r=await pending;
      eq(r.status,429,'inzwischen ausgeschöpftes Kontingent wird vor dem Modell geprüft');
      eq(r.body.limit,true,'Kontingentgrenze klar gemeldet');eq(s.modelCalls,0,'kein Modellverbrauch trotz altem niedrigen Zähler');
      eq(s.read(),saved,'aktueller Kontostand bleibt vollständig erhalten');eq(s.writes.length,before,'keine weitere Kontoschreibung');
     });
     for(const kind of ['GET','RUN'])await probe(`${kind}/cache-frisch`,async()=>{
      const s=await fixture(`${kind}/cache-frisch`,{fresh:true});const r=await s.handler(kind);
      eq(r.status,200,'frischer Cache erlaubt bestehenden Zugang');eq(s.stripeCalls,0,'frischer Cache ohne Stripe-Aufruf');eq(s.modelCalls,kind==='RUN'?1:0,'Cache-Kontrolle: konkrete Modellanzahl');eq(s.read().profil,s.initial.profil,'Cache-Kontrolle: Profil unverändert');eq(s.read().aboStand,s.initial.aboStand,'Cache-Kontrolle: Messzeit unverändert');
     });
     for(const kind of ['GET','RUN'])for(const code of [401,500,'netz'])await probe(`${kind}/fehler-ueber24h/${code}`,async()=>{
      const s=await fixture(`${kind}/fehler-ueber24h/${code}`,{tooOld:true});const pending=s.handler(kind);await waitStripe(s,pending);stripe(s,typeof code==='number'?code:500,code==='netz');const r=await pending;
      eq(r.status,kind==='GET'?200:402,'alte Statusmessung bei Fehler konkret gesperrt');eq(s.modelCalls,0,'nach über24h keinem erlaubten Modellaufruf');eq(s.read().aboStand,s.initial.aboStand,'Fehler schreibt keine neue Messzeit');if(kind==='GET')eq(r.body.aktiv,false,'GET meldet unbekannten Status inaktiv');
     });
    }finally{globalThis.fetch=originalFetch;}
    const passed=checks.filter(c=>c.passed).length,failed=checks.length-passed;
    console.log(`${passed} ok, ${failed} Fehler, ${runtimeErrors.length} Laufzeitfehler; ${cases.length} Abo-Wartefälle`);
    if (failed || runtimeErrors.length) { for (const c of checks.filter(c=>!c.passed)) console.error('FEHLER: '+c.case+': '+c.name); for (const e of runtimeErrors) console.error('LAUFZEITFEHLER: '+e.name+': '+e.error); process.exitCode=1; }
  }

} finally {
  globalThis.fetch = fetchVorher;
  rmSync(temp, { recursive: true, force: true });
}
console.log(`${gut} ok, ${fehler} Fehler, ${laufzeitfehler} Laufzeitfehler; ${modellaufrufe} abgefangene Modellaufrufe`);
if (fehler || laufzeitfehler) process.exitCode = 1;
