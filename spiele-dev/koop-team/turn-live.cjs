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
    await c.route('**/js/werkstatt.js?*',r=>r.fulfill({contentType:'application/javascript',body:"// CC0 aus models/stl/cc0_*.stl, Z nach Y gedreht, 8 Bit je Koordinate.\n// Die Objekte einer Gruppe teilen einen Zeichenaufruf. Keine STL-Laufzeitbibliothek.\n(function(){\nconst daten={\n \"log_stack\": [\n  0.2991,\n  0.5,\n  0.4879,\n  \"CR8HGwD4CR/4GwD4CR8HGwAHPwAHGwD4GwAHGwD4PwAHPwD4FjXJADTGDijJADTGFjXJBTzGDii6ADTGADS9ADTGDii6DijJGwAHIQsHPwAHIQsHGwAHCR8HIQsHCR8HFR8HFR8HCR8HGz4HFR8HGz4HITMHITMHGz4HOTMHOQsHPwAHIQsHPwAHOQsHUR8HUR8HOQsHRB8HUR8HRB8HOTMHUR8HOTMHPz4HPz4HOTMHGz4HI2ZAHm1QHG1EHm1QI2ZAJ2ZRADS9FjW6Dii6FjW6ADS9BTy9FjXJBTy9BTzGBTy9FjXJFjW6PwD4OQv4GwD4OQv4PwD4UR/4OQv4UR/4RR/4RR/4UR/4Pz74RR/4Pz74OTT4OTT4Pz74ITT4IQv4GwD4OQv4GwD4IQv4CR/4CR/4IQv4FR/4CR/4FR/4ITT4CR/4ITT4Gz74Gz74ITT4Pz74L3RPHm1QJ2ZRHm1QL3RPJHdOJj4NLEkMPz4ILEkMJj4NFF0RLEkMFF0RIF0OIF0OFF0RJnwNIF0OJnwNLHIMLHIMJnwNQ3IHQ0kHPz4ILEkMW10CPz4IQ0kHPz4IW10CST4GW10CQ0kHTl0FW10CTl0FQ3IHW10CQ3IHSXwGSXwGQ3IHJnwNez7xWD75Yz72WD75ez7xdUnydUnyez7xjV3tdUnyjV3tgV3wgV3wjV3te3zxgV3we3zxdXLydXLye3zxXnL3Xkn3WD75dUnyWD75Xkn3R138R138Xkn3U136R138U136XnL3R138XnL3WHz5WHz5XnL3e3zxJHdOHG1EHm1QHG1EJHdOIndDhwD/gAv/YwD/gAv/hwD/mR//gAv/mR//jB//jB//mR//hz7/jB//hz7/gDT/gDT/hz7/aTT/aQv/YwD/gAv/YwD/aQv/UR//UR//aQv/XR//UR//XR//aTT/UR//aTT/Yz7/Yz7/aTT/hz7/UR/4YwD/UR//YwD/UR/4YwAAYwAAUR/4UR8HYwAAUR8HUR8AWHz5SXwGJnwNSXwGWHz5e3zxJHdOLHQ+IndDLHQ+JHdOL3RPhwAAmR//hwD/mR//hwAAmR8AST4GPz6BPz4IPz6BST4GWD75WD75ST4GYz59WD75Yz59Yz72FF0RWD75R138WD75FF0RPz6BPz6BFF0RJj4NHG1ELHQ+I2ZALHQ+HG1EIndDYwAAaQsAhwAAaQsAYwAAUR8AaQsAUR8AXR8AXR8AUR8AYz4AXR8AYz4AaTMAaTMAYz4AgDMAgAsAhwAAaQsAhwAAgAsAmR8AmR8AgAsAjB8AmR8AjB8AgDMAmR8AgDMAhz4Ahz4AgDMAYz4AjV3tSXwGe3zxSXwGjV3tW10CmR8Ahz7/mR//hz7/mR8Ahz4AYz7/ez7xYz72ez7xYz7/hz7/hz4Aez7xhz7/Yz4Aez7xhz4Aez7xYz4AYz59Yz72UR//Yz7/UR//Yz72UR/4UR/4Yz72UR8HUR8HYz72Yz59UR8HYz59Yz4AUR8HYz4AUR8AWHz5L3RPJ2ZRL3RPWHz5JnwNL3RPJnwNLHQ+LHQ+JnwNFF0RR138J2ZRFF0RJ2ZRR138WHz5FF0RJ2ZRI2ZAFF0RI2ZALHQ+hwAAYwD/YwAAYwD/hwAAhwD/Yz59jV3tez7xjV3tYz59W10CW10CYz59ST4GPwAHUR/4PwD4UR/4PwAHUR8HUR8HPz74UR/4Pz74UR8HPz6BPz6BUR8HPz4IPz4IUR8HPz4HPz74Gz4HGz74Gz4HPz74Jj4NJj4NPz74Pz6BJj4NPz4HGz4HPz4HJj4NPz4IBTy9ADTGBTzGADTGBTy9ADS9Gz74FjXJCR/4FjXJGz74Gz4HFjXJGz4HFjW6FjW6Gz4HDii6DijJCR/4FjXJCR/4DijJCR8HCR8HDijJDii6CR8HDii6Gz4HjB//aQv/gAv/aQv/jB//XR//XR//jB//gDT/XR//gDT/aTT/IF0OQ0kHLEkMQ0kHIF0OTl0FTl0FIF0OLHIMTl0FLHIMQ3IHgV3wXkn3dUnyXkn3gV3wU136U136gV3wdXLyU136dXLyXnL3XR8AgAsAaQsAgAsAXR8AjB8AjB8AXR8AaTMAjB8AaTMAgDMARR/4IQv4OQv4IQv4RR/4FR/4FR/4RR/4OTT4FR/4OTT4ITT4FR8HOQsHIQsHOQsHFR8HRB8HRB8HFR8HITMHRB8HITMHOTMH\"\n ],\n \"crate\": [\n  0.5,\n  0.5,\n  1.0,\n  \"8v8N//IN8vIAAA3yDQDyDQ3/8gDy/w3y8g3//w0N8gAN8g0ADQ0ADQANAA0NDf8NDfIAAPINAPLyDfL/Df/y8vL///Ly8v/yn/IAv78Gn78Gv78Gn/IA8vIAQED5DfL/DQ3/DfL/QED5QL/58r+/8kBA8r9A8kBA8r+/8kC/DfIAYL8GQL8GYL8GDfIAYPIADQDyYAANYADyYAANDQDyDQANn/8N8v/y8v8N8v/yn/8Nn//y8kBA/w3y/w0N/w3y8kBA8kC/YED5DQ3/YA3/DQ3/YED5QED58vL/v0D58g3/v0D58vL/v7/5nwDy8gAN8gDy8gANnwDynwANDQANYA0AYAANYA0ADQANDQ0ADf/yYPL/YP/yYPL/Df/yDfL/8gDy/w0N/w3y/w0N8gDy8gANDUBAAPINAA0NAPINDUBADb9AYPL/QL/5YL/5QL/5YPL/DfL/n/IA8v8N8vIA8v8Nn/IAn/8N//Ly8kC/8r+/8kC///Ly/w3yv0D5nw3/8g3/nw3/v0D5n0D5DfIAYP8NYPIAYP8NDfIADf8N8vL/n7/5v7/5n7/58vL/n/L/8vL//w3y//Ly/w3y8vL/8g3/APINDQ0AAA0NDQ0AAPINDfIADQ3/YADyYA3/YADyDQ3/DQDyDf8NYP/yYP8NYP/yDf8NDf/y8vIA/w0N8g0A/w0N8vIA//IN8vL/n//yn/L/n//y8vL/8v/yn0AG8g0Anw0A8g0An0AGv0AGv0D5YED5n0D5YED5v0D5QED5QED5v0D5v7/5QED5v7/5QL/5QL/5v7/5n7/5QL/5n7/5YL/5nwAN8g0A8gAN8g0AnwANnw0ADQ3/APLyAA3yAPLyDQ3/DfL/QEAGn0AGYEAGn0AGQEAGv0AGv0AGQEAGQL8Gv0AGQL8Gv78Gv78GQL8GYL8Gv78GYL8Gn78GAPINDf/yDf8NDf/yAPINAPLyAA3yDQANDQDyDQANAA3yAA0N8v8N//Ly//IN//Ly8v8N8v/y8r9A/w0N//IN/w0N8r9A8kBAnw3/8gDy8g3/8gDynw3/nwDy//Ly8r9A//IN8r9A//Ly8r+/Db9AAPLyAPINAPLyDb9ADb+/DUC/Db9ADUBADb9ADUC/Db+/QEAGYA0ADQ0AYA0AQEAGYEAGAA3yDUBAAA0NDUBAAA3yDUC/v0AG8vIA8g0A8vIAv0AGv78GDfIAQEAGDQ0AQEAGDfIAQL8GAA3yDb+/DUC/Db+/AA3yAPLyn/L/YL/5n7/5YL/5n/L/YPL/YP8Nn//yn/8Nn//yYP8NYP/yYP8Nn/IAYPIAn/IAYP8Nn/8NYA0AnwANYAANnwANYA0Anw0AYA3/nwDynw3/nwDyYA3/YADyYPIAn78GYL8Gn78GYPIAn/IAYADynwANnwDynwANYADyYAANn//yYPL/n/L/YPL/n//yYP/yYA0An0AGnw0An0AGYA0AYEAGnw3/YED5YA3/YED5nw3/n0D5\"\n ],\n \"barrel\": [\n  0.3437,\n  0.3437,\n  1.0,\n  \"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EgASEgCeAABpEgASAABpAABGaSCvRgCvaQCvRgCvaSCvRiCvEiASRgAAEgASRgAAEiASRiAAEgCeACBpAABpACBpEgCeEiCenv+ead+vnt+ead+vnv+eaf+vAABGEiASEgASEiASAABGACBGryBprwBGryBGrwBGryBprwBpaf8Ant8Sad8Ant8Saf8Anv8SRv8Aad8ARt8Aad8ARv8Aaf8AniCerwBpryBprwBpniCengCeRiAAaQAARgAAaQAARiAAaSAAniCeaQCvngCeaQCvniCeaSCvr/9pr99Gr/9Gr99Gr/9pr99pryBGngASniASngASryBGrwBGnv8Sr/9pr/9Gr/9pnv8Sn/9Jn/9Jnv8Skf8en/9mr/9pn/9Jkf8env8Saf8Ar/9pn/9mnv+ekf8eaf8AZv8Qnv+en/9mkf+Rnv+ekf+Raf+vaf+vkf+RZv+fZv8Qaf8ARv8AZv8QRv8ASf8QSf8QRv8AHv8eHv8eRv8AEv8SHv8eEv8SEP9JEP9JEv8SAP9Gaf+vZv+fRv+vRv+vZv+fSf+fRv+vSf+fHv+RRv+vHv+REv+eEP9JAP9GEP9mEv+eHv+REP9mAP9pEP9mAP9GEv+eEP9mAP9pniASryBpryBGryBpniASpyBIpyBIniASlyAYpyBoryBppyBIlyAYniASaSAAryBppyBoniCelyAYaSAAaCAIniCepyBolyCXniCelyCXaSCvaSCvlyCXaCCnaCAIaSAARiAAaCAIRiAASCAISCAIRiAAGCAYGCAYRiAAEiASGCAYEiASCCBICCBIEiASACBGaSCvaCCnRiCvRiCvaCCnSCCnRiCvSCCnGCCXRiCvGCCXEiCeCCBIACBGCCBoEiCeGCCXCCBoACBpCCBoACBGEiCeCCBoACBpnmASr2Bpr2BGr2BpnmASp2BIr2Bpp2BIp2Bop2BInmASl2AYp2BonmCer2Bpl2AYnmASaWAAnmCep2Bol2CXl2AYaWAAaGAInmCel2CXaWCvaWCvl2CXaGCnaGAIaWAARmAAaGAIRmAASGAISGAIRmAAGGAYGGAYRmAAEmASGGAYEmASCGBICGBIEmASAGBGaWCvaGCnRmCvRmCvaGCnSGCnRmCvSGCnGGCXRmCvGGCXEmCeCGBIAGBGCGBoEmCeGGCXCGBoAGBpCGBoAGBGEmCeCGBoAGBpnv+er99pr/9pr99pnv+ent+eAN9pAP9GAN9GAP9GAN9pAP9pnp+er59Gr59pr59Gnp+ep59op59onp+el5+Xp59Ir59Gp59ol5+Xnp+eaZ+vr59Gp59Inp8Sl5+XaZ+vaJ+nnp8Sp59Il58Ynp8Sl58YaZ8AaZ8Al58YaJ8IaJ+naZ+vRp+vaJ+nRp+vSJ+nSJ+nRp+vGJ+XGJ+XRp+vEp+eGJ+XEp+eCJ9oCJ9oEp+eAJ9paZ8AaJ8IRp8ARp8AaJ8ISJ8IRp8ASJ8IGJ8YRp8AGJ8YEp8SCJ9oAJ9pCJ9IEp8SGJ8YCJ9IAJ9GCJ9IAJ9pEp8SCJ9IAJ9GEt+eAP9pAN9pAP9pEt+eEv+eaSAAngASaQAAngASaSAAniASRiCvEgCeRgCvEgCeRiCvEiCeAN9GEv8SEt8SEv8SAN9GAP9Gkfcen/dmn/dJn/dmkfcekfeRkfeRkfceZvcQkfeRZvcQZvefZvefZvcQSfefSfefZvcQSfcQSfefSfcQQPdQQPdQSfcQHvceQPdgSfefQPdQQPdQHvceOPdISfefQPdgHveROPdIHvceKPdIHveRQPdgOPdoKPdIHvceIPdQHveROPdoKPdoHveRKPdoIPdgIPdQHvceIPdgIPdgHvceHveRHveRHvceEPdmEPdmHvceEPdJaWAAnlASaVAAnlASaWAAnmASEv8SRt8AEt8SRt8AEv8SRv8Aaf+vRt+vad+vRt+vaf+vRv+vRmAAaVAARlAAaVAARmAAaWAAAABpACBGAABGACBGAABpACBpIPdgIP9QIPdQIP9QIPdgIP9gKP9IOPdIKPdIOPdIKP9IOP9IQP9QOPdIOP9IOPdIQP9QQPdQOP9oKPdoOPdoKPdoOP9oKP9oOP9oQPdgQP9gQPdgOP9oOPdoIPdQKP9IKPdIKP9IIPdQIP9QQP9gQPdQQP9QQPdQQP9gQPdgKPdoIP9gIPdgIP9gKPdoKP9oGGCXCJ9oCGBoCJ9oGGCXGJ+XCGBoCJ9ICGBICJ9ICGBoCJ9op59Il2AYl58Yl2AYp59Ip2BIl5+Xp2Bop59op2Bol5+Xl2CXOP9IQP9gQP9QQP9gOP9IOP9oOP9oOP9IKP9IOP9oKP9IKP9oKP9oKP9IIP9QKP9oIP9QIP9gaJ8Il2AYaGAIl2AYaJ8Il58YSJ+nGGCXSGCnGGCXSJ+nGJ+Xp59op2BIp59Ip2BIp59op2BoGJ8YSGAIGGAYSGAIGJ8YSJ8ICGBIGJ8YGGAYGJ8YCGBICJ9ISJ8IaGAISGAIaGAISJ8IaJ8Il5+XaGCnl2CXaGCnl5+XaJ+naJ+nSGCnaGCnSGCnaJ+nSJ+n\"\n ],\n \"rock_small\": [\n  0.5,\n  0.5,\n  0.53,\n  \"eIeiZIdHUoeHZIdHeIeipYdHpYdHeIeir4dr/wB/eIeigAD/eIei/wB/r4drZIdH2gAALwAA2gAAZIdHpYdHUoeHLwAAAACkLwAAUoeHZIdHeIeiAACkgAD/AACkeIeiUoeHLwAAgAD/AACkgAD/LwAA2gAAgAD/2gAA/wB/2gAAr4dr/wB/r4dr2gAApYdH\"\n ],\n \"bush\": [\n  0.5,\n  0.5,\n  0.5981,\n  \"m2RGgH0cZGRGZGRGgH0cm2RGlRVRdgB2ahVRdgB2lRVRiQB2ahVRdgB2lRVRiQB2lRVRdgB245mAuXpkuXqbuXqbuXpk45mAWkSZiQCJdgCJiQCJWkSZpUSZdgCJiQCJWkSZpUSZWkSZiQCJKy9kACSFKy+bKy+bACSFKy9kuXqbmVJamVKlmVJauXqbuXpkmVKlmVJauXqbuXpkuXqbmVJam2RGWkNmpUNmWkNmm2RGZGRGpUNmWkNmm2RGZGRGm2RGWkNmWjGuiQCJdgCJiQCJWjGupTGudgCJiQCJWjGupTGuWjGuiQCJm0XUZEXUhTT/hTT/ZEXUm0XUUQ6VKQWJUQ5qUQ5qKQWJUQ6VZEXUpTGuWjGupTGuZEXUm0XUWjGupTGuZEXUm0XUZEXUpTGuUSKlKy9kKy+bKy9kUSKlUSJaKy+bKy9kUSKlUSJaUSKlKy9k1FObrjxarjylrjxa1FOb1FNkrjylrjxa1FOb1FNk1FObrjxaZGW5pUSZWkSZpUSZZGW5m2W5WkSZpUSZZGW5m2W5ZGW5pUSZm0QrejQAZEQrZEQrejQAm0QrpUNmdgB2iQB2dgB2pUNmWkNmiQB2dgB2pUNmWkNmpUNmdgB2m2W5ZGW5gH7jgH7jZGW5m2W5RkZkHFeARkabRkabHFeARkZklRWuiQfWahWuahWuiQfWlRWupTFRZEQrWjFRZEQrpTFRm0QrWjFRZEQrpTFRm0QrpTFRZEQrdgCJUSJaUSKlUSJadgCJdgB2USKlUSJadgCJdgB2dgCJUSJaZi+lRkZkRkabRkZkZi+lZi9aRkabRkZkZi+lZi9aZi+lRkZkdgCJZi9aZi+lZi9adgCJdgB2Zi+lZi9adgCJdgB2dgCJZi9adgCJlRWuahWulRWudgCJiQCJahWulRWudgCJiQCJdgCJlRWupTFRdgB2iQB2dgB2pTFRWjFRiQB2dgB2pTFRWjFRpTFRdgB2rjxaiQCJrjyliQCJrjxaiQB2rjyliQCJrjxaiQB2rjxaiQCJlRVRahVRdgcpdgcpahVRlRVRrhlqiQCJiQB2iQCJrhlqrhmViQB2iQCJrhlqrhmVrhlqiQCJ1gh2rhmVrhlqrhlqrhmV1gh2/z961FNk1FOb1FOb1FNk/z96mVJaiQCJmVKliQCJmVJaiQB2mVKliQCJmVJaiQB2mVJaiQCJdgB2UQ6VUQ5qUQ6VdgB2dgCJUQ5qUQ6VdgB2dgCJdgB2UQ6V\"\n ],\n \"flower_purple\": [\n  0.4334,\n  0.5,\n  0.8717,\n  \"kwBvdgCAdgBedgCAkwBvdgChdgChkwBvkwCQkwCQkwBvsACAhI1vkwBvdgBekwBvhI1vsACAsACAhI1voo1/oo1/hI1vjo10oo1/jo10k413oo1/k413mI16hI2QdgCAdgChdgCAhI2QhI2FdgCAhI2FhI1/dgCAhI1/dgBedgBehI1/hI16dgBehI16hI1voo1/kwCQsACAkwCQoo1/dgChdgChoo1/hI2QhI2Qoo1/mI2FhI2QmI2Fk42IhI2Qk42Ijo2LyVdfkwBvsACAkwBvyVdfdgBedgBeyVdfhlc4sACAkwBvyVdfdgBeyVdfkwBvhlc4yVdfdgBeqGIT3UIRv0IA3UIRqGIT2GIvv0IA3UIRqGIT2GIvqGIT3UIRyVdfqGIThlc4qGITyVdf2GIvhlc4qGITyVdf2GIvyVdfqGITHGJkAEKRHGKbAEKRHGJkAEJuHGKbAEKRHGJkAEJuHGJkAEKRTVemHGJkHGKbHGJkTVemTVdZHGKbHGJkTVemTVdZTVemHGJkdgChTVdZTVemTVdZdgChdgCATVdZdgCAdgBeTVemTVdZdgChdgCAdgChTVdZdgBedgCATVdZ2GLQv0L/3ULuv0L/2GLQqGLs3ULuv0L/2GLQqGLs2GLQv0L/qGLsyVeghlfHyVegqGLs2GLQhlfHyVegqGLs2GLQqGLsyVeghlfHkwCQdgChkwCQhlfHsACAsACAhlfHyVegdgChkwCQhlfHsACAhlfHkwCQyVeghlfHsACAjt60P7ZNjrbWP7ZNjt60Z95wjo1bb42ST41bb42Sjo1bhI1vhI1vjo1bjo10zY1bjo10jo1bjo10zY1bk413k413zY1bmI16mI16zY1boo1/oo1/zY1bro2ShI2Qb42ShI1vb42ShI2Qjo3IhI2QhI1vhI16hI2QhI16hI1/hI2QhI1/hI2Fjo3IhI2Qjo2Ljo3Ijo2Lk42Ijo3Ik42Iro2Sro2Sk42ImI2Fro2SmI2Foo1/jo3I3bZNjrbW3bZNjo3Iro2S3bZNro2SzY1bP7ZNjo3IjrbWjo3IP7ZNb42Sb42SP7ZNT41bP7ZNjo1bT41bjo1bP7ZNzY1bzY1bP7ZN3bZNZ95w3bZNP7ZN3bZNZ95wtt5wtt5wZ95wjt603bZNjt60jrbWjt603bZNtt5w\"\n ]\n}\nfunction modell(T,teile){\n const p=[],farben=[],farbe=new T.Color()\n for(const [art,x,y,z,k,w] of teile){\n  const [mx,mz,h,code]=daten[art],bytes=atob(code),c=Math.cos(w),s=Math.sin(w)\n  for(let j=0;j<bytes.length;j+=9){\n   const punkt=i=>bytes.charCodeAt(j+i)/255\n   const hoehe=(punkt(1)+punkt(4)+punkt(7))/3/h\n   const palette={\n    log_stack:Math.max(punkt(2),punkt(5),punkt(8))-Math.min(punkt(2),punkt(5),punkt(8))<.02?0xefbb75:0x835034,\n    barrel:Math.abs(hoehe-.5)>.26&&Math.abs(hoehe-.5)<.42?0x374747:0xaa6336,\n    crate:hoehe>.94?0xe5ab63:0xb47642,rock_small:0x898478,\n    bush:hoehe>.55?0x87ab49:0x446c39,flower_purple:hoehe>.58?0xcf83e5:0x4e853e\n   }\n   farbe.setHex(palette[art]).convertSRGBToLinear().multiplyScalar(.89+.04*((j/9)%5))\n   for(let i=0;i<9;i+=3){\n    const a=punkt(i)-mx,b=punkt(i+2)-mz\n    p.push(x+k*(a*c+b*s),y+k*punkt(i+1),z+k*(b*c-a*s))\n    farben.push(farbe.r,farbe.g,farbe.b)\n   }\n  }\n }\n const geo=new T.BufferGeometry()\n geo.setAttribute(\"position\",new T.Float32BufferAttribute(p,3))\n geo.setAttribute(\"color\",new T.Float32BufferAttribute(farben,3))\n geo.computeVertexNormals()\n const m=new T.Mesh(geo,new T.MeshLambertMaterial({vertexColors:true}))\n m.receiveShadow=m.castShadow=true\n return m\n}\nconst garten={\n holzlager:[[\"log_stack\",0,0,0,1.48,1.57],[\"rock_small\",.58,0,.41,.36,.3]],\n obsthof:[[\"crate\",-.41,0,.05,.7,.1],[\"barrel\",.35,0,-.1,1.03,-.15],[\"crate\",-.37,.7,.05,.42,-.14]],\n bluete:[[\"bush\",0,-.05,-.12,1.26,.2],[\"flower_purple\",-.42,0,.36,.47,-.6],[\"flower_purple\",.16,0,.42,.54,.3],[\"rock_small\",.58,0,.21,.44,.7]]\n}\nwindow.Werkstatt={\n moebel(T,id){return modell(T,garten[id])},\n ufer(T,gruppe,boden){\n  const liste=[[\"log_stack\",-64.6,53.9,1.58,1.17],[\"rock_small\",-63.9,54.5,.5,.8],[\"bush\",-73.4,52.9,1.3,.5],[\"flower_purple\",-72.8,52.5,.62,.3],[\"flower_purple\",-73.2,53.5,.52,-.4]]\n  const m=modell(T,liste.map(([art,x,z,k,w])=>[art,x,boden(x,z)-.04,z,k,w]))\n  m.name=\"Brennholz am Fischgestell\"\n  gruppe.add(m)\n }\n}\n})()\n"}))
    await c.route('**/js/traumhaus-missionen.js?*',async r=>{const response=await r.fetch(),zeilen=(await response.text()).match(/[^\n]*\n|[^\n]+$/g);for(const [i,n,x] of [[43, 0, ["      ]\n", "    },\n", "    {\n", "      id: 'garten', name: 'G\u00e4rtnerei am Nordpark', symbol: '\ud83c\udf3f', reward: 260,\n", "      description: 'Hole Setzlinge im Depot, bepflanze den Park und melde die Lieferung im Forum.',\n", "      stages: [\n", "        { anchor: 'depot', requirement: 'foot', holdSeconds: 0, title: 'Setzlinge abholen', action: 'Kisten nehmen' },\n", "        { anchor: 'nordpark', requirement: 'foot', holdSeconds: 3, title: 'Am Nordpark pflanzen', action: 'Pflanzen' },\n", "        { anchor: 'forum', requirement: 'foot', holdSeconds: 0, title: 'Lieferung best\u00e4tigen', action: 'Abrechnen' }\n", "      ]\n", "    },\n", "    {\n", "      id: 'shuttle', name: 'Bahnhofshuttle', symbol: '\ud83d\ude95', reward: 320,\n", "      description: 'Fahre zum Bahnhof und bringe die G\u00e4ste \u00fcber das Forum zum Motorsportpark.',\n", "      stages: [\n", "        { anchor: 'bahnhof', requirement: 'car', holdSeconds: 0, title: 'G\u00e4ste am Bahnhof abholen', action: 'Einsteigen lassen' },\n", "        { anchor: 'forum', requirement: 'car', holdSeconds: 0, title: 'Am Forum halten', action: 'Zwischenhalt' },\n", "        { anchor: 'track', requirement: 'car', holdSeconds: 0, title: 'Am Motorsportpark halten', action: 'Fahrt beenden' }\n"]]])zeilen.splice(i,n,...x);await r.fulfill({response,body:zeilen.join('')})})
    await c.route('**/traumhaus?*',async r=>{const response=await r.fetch(),zeilen=(await response.text()).match(/[^\n]*\n|[^\n]+$/g);for(const [i,n,x] of [[21949, 2, ["  // Kein Stadtbild hinter der undurchsichtigen Startkarte im Hochformat.\n", "  if(!running&&_mobil&&W<H)return;\n", "  if(running||(++_menuTakt%5===0)){\n", "    gruppenSicht();himmelFolgen();\n"]], [21560, 0, ["  if(document.hidden||(!running&&hausGast)){last=now;return}\n", "  if(_sparHandy&&now-letzteZeichnung<15)return;\n", "  letzteZeichnung=now;\n"]], [21557, 0, ["var letzteZeichnung=0,hausGast=parent!==window&&new URLSearchParams(location.search).has(\"duo\");\n"]], [21424, 0, ["  window.addEventListener(\"pagehide\",function(){if(running&&mpHost)saveGame();});\n", "  // Nach einem App-Wechsel nur den eigenen Platz wieder anmelden.\n", "  var weg=false;\n", "  document.addEventListener(\"visibilitychange\",function(){\n", "    if(document.hidden){weg=true;stadtPedaleLos();steer.x=steer.z=0;return;}\n", "    if(!weg)return;\n", "    weg=false;last=performance.now();\n", "    if(!mpHost&&kanal.status===\"connected\")netSend({t:\"hallo\",n:myName});\n", "  });\n"]], [21262, 1, ["  try{if(!hausGast&&(!MPs||mpHost)&&!localStorage.getItem(\"th_intro_seen\")){var _ic=document.getElementById(\"introCard\");\n"]], [19914, 3, ["  document.getElementById('stadtTitel').textContent='\ud83d\udccb Stadtmissionen';document.getElementById('stadtBeschreibung').textContent='Sechs Auftr\u00e4ge mit mehreren Etappen. Geld gibt es nach dem vollst\u00e4ndigen Abschluss \u2013 einmal je Auftrag. Dein Fortschritt geh\u00f6rt zum Spielstand. Im Koop f\u00fchrt der Gastgeber den Auftrag.';\n", "  var s=missionStand();if(!s)return;var progress=document.createElement('progress');progress.className='mission-progress';progress.max=TraumMission.definitions.length;progress.value=Object.keys(s.done).length;progress.setAttribute('aria-label','Stadtmissionen abgeschlossen');box.appendChild(progress);\n", "  var info=document.createElement('p');info.textContent=Object.keys(s.done).length+' / '+progress.max+' Auftr\u00e4ge abgeschlossen';box.appendChild(info);var grid=document.createElement('div');grid.className='mission-grid';\n"]], [19909, 1, ["  if(MPs&&!mpHost)return;\n", "  if(missionBereit(m)){b.textContent=MISSION.hold?m.step.action+' \u2026':m.def.symbol+' '+m.step.action;b.onclick=missionAktion;b.style.display='block';}\n"]], [19906, 1, ["  if(MISSION.hold)text=m.step.action+' \u00b7 '+Math.min(100,Math.floor(100*MISSION.hold.t/m.step.holdSeconds))+' %';\n"]], [19901, 1, ["  if(MISSION.hold){var h=MISSION.hold;if(h.id!==m.active.id||h.step!==m.active.step||!missionBereit(m)||Math.hypot(me.x-h.x,me.z-h.z)>1.5){MISSION.hold=null;hint('Unterbrochen. Bleib am Ziel stehen und versuche es erneut.');}else{h.t+=delta;sims[meinSi()]._manualT=clock;if(h.t>=m.step.holdSeconds){missionAktion();return;}}}\n"]], [19900, 0, ["  if(MPs&&!mpHost){MISSION.hold=null;}\n"]], [19898, 1, ["  var m=missionDaten(),hud=document.getElementById('missionHud'),pause=missionPause();hud.style.display=m&&!pause&&!OEV.ride?'flex':'none';\n"]], [19890, 1, ["  stats.stadtMissionen=r.state;auftragTeilen();globalThis.Sternpass?.punkt();MISSION.hold=null;beep(800,.1,'triangle',.05);\n"]], [19887, 1, ["  if(m.step.holdSeconds&&!MISSION.hold){var p=spielerPos();MISSION.hold={id:m.active.id,step:m.active.step,t:0,x:p.x,z:p.z};simGeste(sims[meinSi()],'winken');hint(m.def.id==='garten'?'Pflanzen l\u00e4uft. Bleib kurz stehen.':'Reparatur l\u00e4uft. Bleib kurz beim Technikpunkt.');return;}\n"]], [19878, 1, ["function missionAbbruch(){if(missionGast())return;var s=missionStand();if(!s||!s.active)return;stats.stadtMissionen=TraumMission.cancel(s).state;auftragTeilen();MISSION.hold=null;MISSION.ring.visible=false;document.getElementById('missionHud').style.display='none';gpsWeg();saveGame();hint('Auftrag abgebrochen. Du kannst ihn erneut annehmen.');}\n"]], [19874, 1, ["  var r=TraumMission.begin(missionStand(),id);if(!r.ok)return;stats.stadtMissionen=r.state;MISSION.hold=null;MISSION.last=performance.now();MISSION.neu=false;auftragTeilen();\n"]], [19839, 0, ["function auftragTeilen(){\n", "  if(MPs&&mpHost)netSend({t:\"auftrag\",stand:missionStand()});\n", "}\n"]], [19396, 0, ["    if(MPs&&MPs.namen&&!mpHost&&def.size){\n", "      netSend({t:\"kauf\",id:curItem,x:c.gx,y:c.gy,r:curRot});return;\n", "    }\n"]], [18272, 0, ["  addEventListener(\"blur\",function(){if(jid!==null)joyEnd({pointerId:jid});});\n", "  document.addEventListener(\"visibilitychange\",function(){if(document.hidden&&jid!==null)joyEnd({pointerId:jid});});\n"]], [18265, 1, ["    var dx=(e.clientX-r.left-r.width/2)/(r.width*.36),dz=(e.clientY-r.top-r.height/2)/(r.height*.36);\n", "    if(dx*dx+dz*dz<.0064)dx=dz=0;\n"]], [16606, 1, ["  if(gas<0.12)gas=0;if(brk<0.12)brk=0;lenk=Math.sign(lenk)*Math.pow(Math.min(1,Math.max(0,(Math.abs(lenk)-.12)/.88)),1.35);\n"]], [15465, 0, ["  // Der Gastgeber entscheidet auch bei gleichzeitigen K\u00e4ufen auf derselben Fl\u00e4che.\n", "  if(m.t===\"auftrag\"&&!mpHost&&window.TraumMission){\n", "    stats.stadtMissionen=TraumMission.sanitize(m.stand);\n", "    if(missionAn()){missionGPS();hint(missionDaten().step.title);}else gpsWeg();\n", "    return;\n", "  }\n", "  if(m.t===\"furn\"){\n", "    var ding=defOf(m.id);\n", "    if(!ding||!Number.isInteger(m.x)||!Number.isInteger(m.y)||!Number.isInteger(m.r)||typeof m.fid!==\"string\")return;\n", "    if(furnVonFid(m.fid))return;\n", "    if(mpHost&&MPs&&MPs.namen&&m._von&&ding.size&&!ding.car&&!ding.pet&&!footprintFree(ding,m.x,m.y,m.r)){\n", "      MPs.sendAn(m._von,{t:\"bauBelegt\",fid:m.fid,sn:snapshot()});\n", "      return;\n", "    }\n", "  }\n", "  if(m.t===\"kauf\"&&mpHost&&MPs&&m._von){\n", "    var artikel=defOf(m.id);\n", "    if(!artikel||!artikel.size||!Number.isInteger(m.x)||!Number.isInteger(m.y)||!Number.isInteger(m.r)||m.r<0||m.r>3)return;\n", "    if(!footprintFree(artikel,m.x,m.y,m.r)||geld<artikel.cost){\n", "      MPs.sendAn(m._von,{t:\"kaufNein\"});return;\n", "    }\n", "    doPlaceFurn(m.id,m.x,m.y,m.r);\n", "    geld-=artikel.cost;geldSend();stats.moebelGekauft++;updHUD();return;\n", "  }\n", "  if(m.t===\"kaufNein\"&&!mpHost){hint(\"Platz belegt oder Guthaben zu niedrig.\");return;}\n", "  if(m.t===\"bauBelegt\"&&!mpHost){\n", "    var abgelehnt=furnVonFid(m.fid);\n", "    if(abgelehnt){\n", "      loadSnapshot(m.sn);\n", "      hint(\"Platz schon belegt. Bitte w\u00e4hle ein anderes Feld.\");\n", "    }\n", "    return;\n", "  }\n"]], [15244, 1, ["function doPlaceFurn(id,gx,gy,rot,silent,fid,lv){var f=fid||(\"f\"+(fidC++)+(mpHost?\"h\":\"g\"+meinSi()));applyFurn(id,gx,gy,rot,f,lv);if(!silent)netSend({t:\"furn\",id:id,x:gx,y:gy,r:rot,fid:f,lv:lv||1});}\n"]], [15149, 1, ["    var quer=Math.abs(Math.sin(m.rotation.y))>.5;\n", "    var tw9=(def.size?def.size[quer?1:0]:1)*CS*0.92,td9=(def.size?def.size[quer?0:1]:1)*CS*0.92;\n"]], [15147, 0, ["  if(def.werk){m.position.y=.012;return;}\n"]], [14198, 0, ["  {id:\"holzlage\",n:\"Brennholz\",e:\"\ud83e\udeb5\",cost:45,size:[1,1],werk:\"holzlager\"},\n", "  {id:\"obsthof\",n:\"Hofkisten und Fass\",e:\"\ud83e\uddfa\",cost:75,size:[1,1],werk:\"obsthof\"},\n", "  {id:\"bluete\",n:\"Bl\u00fcteninsel\",e:\"\ud83c\udf37\",cost:60,size:[1,1],werk:\"bluete\"},\n"]], [14068, 0, ["  var eintrag=defOf(id);\n", "  if(eintrag&&eintrag.werk&&window.Werkstatt){\n", "    MODELS[id]=Werkstatt.moebel(THREE,eintrag.werk);cb(MODELS[id]);return;\n", "  }\n"]], [13573, 1, ["    planen();\n"]], [13564, 1, ["    if(_sparHandy||st&&!st.classList.contains(\"hide\"))planen();else weiter();\n"]], [13551, 0, ["  var ladeTimer;\n", "  function planen(){\n", "    if(ladeTimer||!schlange.length)return;\n", "    ladeTimer=setTimeout(function(){ladeTimer=0;weiter()},0);\n", "  }\n", "  document.addEventListener(\"visibilitychange\",planen);\n"]], [13539, 1, ["    if(_ladeAlt)return 1e9;\n", "    if(document.hidden)return 0;\n", "    if(st&&!st.classList.contains(\"hide\"))return 4;\n", "    return window._ladeBreite||(!_sparHandy?64:_rrMit>.04?6:16); }\n"]], [3274, 0, ["    // Auf knappen Ger\u00e4ten nur die tats\u00e4chlich sichtbaren Materialien hochladen.\n", "    if(_sparStufe===2)return;\n"]], [811, 1, ["var _rrBoden=_mobil?Math.min(_rrMax,_sparStufe===2?.75:1):0;\n"]], [777, 1, ["<script src=\"/js/werkstatt.js?v=c0255619d113\"></script>\n", "<script src=\"/js/traumhaus-missionen.js?v=99155875f303\"></script>\n"]], [738, 13, ["    <div style=\"font:800 24px system-ui;color:#18483e\">Dein erstes Zuhause</div>\n", "    <div style=\"text-align:left;display:grid;gap:12px;margin-top:16px;font:16px/1.4 system-ui;color:#27483f\">\n", "      <div><b>Laufen</b> mit dem Stick links oder WASD. Tippe auf eine Figur, um ihr zu folgen.</div>\n", "      <div><b>Bauen</b> \u00f6ffnet den Katalog. W\u00e4hle ein M\u00f6bel und tippe auf ein freies Feld.</div>\n", "      <div><b>Auftr\u00e4ge</b> findest du auf der Stadtkarte. Alle vier Tage pr\u00fcft der Inspektor dein Haus.</div>\n"]], [304, 1, ["/* Hochformat startet ohne vorgeschaltetes Drehfenster. */\n"]]])zeilen.splice(i,n,...x);await r.fulfill({response,body:zeilen.join('')})})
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
  for(const key of ["traumhaus", "jump"]){
    schritt('Start '+key)
    if(key==='jump'){
      if(gast){await x.tap('#wechsel');await tap(x,'Spiel wechseln')}
      else await x.locator('#blatt').filter({hasText:'Vorschlag · Neon Jump'}).waitFor()
      await x.tap('[data-ziel="jump"]')
      console.log(gast?'Gast schlägt vor':'Host bestätigt')
    }else if(!gast){
      await x.tap('#wechsel');await tap(x,'Spiel wechseln');await x.tap('[data-ziel="'+key+'"]')
    }
    try{
      await beide(u=>u.waitForSelector('.gastspiel[data-aktiv="'+key+'"]',{timeout:key==="traumhaus"?105000:65000}))
      schritt(key+' · 4 Spieler')
      if(key==='traumhaus'){
        const haus=u=>u.frames().find(f=>f.url().includes('/traumhaus'))
        const zeit=await beide(u=>haus(u).evaluate(()=>[Math.round(performance.now()),__th.lobby().spieler.length,__th.laeuft(),__th.last().dreiecke]))
        console.log('Haus sichtbar',zeit)
        assert(zeit.every(z=>z[1]===4&&z[2]))
        if(gast){
          for(const u of [x,y])await haus(u).evaluate(()=>MP.joinMehr().send({t:'kauf',id:'bluete',x:21,y:14,r:0}))
        }
        await beide(u=>haus(u).waitForFunction(()=>__th.furnIds().bluete===1,null,{timeout:70000}))
        console.log('Doppelkauf · eine Blüteninsel')
      }
      if(key==='traumhaus'&&gast){
        const tab=await x.context().newCDPSession(x)
        await x.evaluate(()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))})
        const haus=x.frames().find(f=>f.url().includes('/traumhaus'))
        await haus.evaluate(()=>{Object.defineProperty(document,'hidden',{value:true,configurable:true});document.dispatchEvent(new Event('visibilitychange'))})
        await x.context().setOffline(true)
        await tab.send('Page.setWebLifecycleState',{state:'frozen'})
        await x.waitForTimeout(15000)
        await tab.send('Page.setWebLifecycleState',{state:'active'})
        await x.context().setOffline(false)
        await x.evaluate(()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))})
        await haus.evaluate(()=>{delete document.hidden;document.dispatchEvent(new Event('visibilitychange'))})
        await x.waitForTimeout(2500)
        await haus.waitForFunction(()=>__th.furnIds().bluete===1&&__th.lobby().spieler.filter(Boolean).length===4)
        await x.waitForSelector('.gastspiel[data-aktiv="traumhaus"]')
        console.log('App-Wechsel im Gastspiel · 15 Sekunden')
      }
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
    if(gast&&await y.locator('.gastspiel').count()){await y.waitForTimeout(1200);await y.getByText("Zurück zur Stadt",{exact:true}).first().tap({timeout:95000});console.log('Rückkehr angetippt')}
    await beide(u=>u.waitForSelector('.gastspiel',{state:'detached',timeout:95000}))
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
