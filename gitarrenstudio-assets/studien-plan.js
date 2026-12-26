/* Zeitbasis 16 Positionen pro Takt. Alle Ansichten und der Mikrofontest
   beziehen ihre Anschläge aus denselben Ereignissen. */
(function(g){
  'use strict';
  const klang={K:'Kick',T:'Tap',N:'Snare',S:'Slap',X:'Snap',g:'Ghost Note'};
  const zahlen=['1','e','&','a','2','e','&','a','3','e','&','a','4','e','&','a'];
  const zaehlzeit=i=>Math.floor(i/4)+1+(i%4?' '+zahlen[i]:'');
  const leer=[0,64,59,55,50,45,40],namen=['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'];
  const ton=(n,b)=>namen[(leer[n]+b)%12];
  const bass=x=>x.nr>=4;
  function taktDaten(u,nummer){
    const solo=u.id.startsWith('solo-');
    const liste=[];
    for(const [i,griff,pegel=.83,dauer] of u.takte[nummer].noten){
      if(klang[griff])liste.push({i,schlag:griff,pegel});
      else for(const n of griff.trim().split(/\s+/)){
        if(!/^[1-6](?:[0-9]|1[012])$/.test(n))throw Error('Ungültige Tabulatur '+n);
        liste.push({i,nr:+n[0],bund:+n.slice(1),pegel,bis:Math.min(16,i+(dauer??16))});
      }
    }
    liste.sort((a,b)=>a.i-b.i);
    const felder=Array.from({length:16},()=>[]);
    for(const x of liste){
      const zelle=felder[x.i];
      if(zelle.some(n=>n.nr===x.nr))throw Error('Doppelanschlag '+u.id+' '+x.i);
      zelle.push(x);
      if(!x.schlag){
        const danach=liste.find(n=>n.i>x.i&&(solo||n.nr===x.nr));
        if(danach)x.bis=Math.min(x.bis,danach.i);
      }
    }
    return felder;
  }
  function stimme(x,modus){
    if(modus==='bass')return bass(x);
    if(modus==='hoch')return !bass(x);
    if(modus==='kern')return x.schlag!=='g';
    return true;
  }
  function auswahl(u,takt){
    if(takt===-1)return u.takte.map((_,i)=>i);
    const bars=Array.isArray(takt)?takt:[takt];
    if(!bars.length||bars.some((n,i)=>!Number.isInteger(n)||!u.takte[n]||i>0&&n!==bars[i-1]+1))
      throw Error('Ungültiger Taktbereich');
    return bars;
  }
  function ablauf(u,{bpm,takt=-1,modus='beispiel',klick='alle',spur='alle',begleitung=false,ohneMich=false,einzaehlen=false}){
    if(!Number.isInteger(bpm)||bpm<36||bpm>140)throw Error('Tempo prüfen');
    const step=15/bpm,folgen=auswahl(u,takt),laenge=folgen.length*16;
    const runden=modus==='antwort'?2:modus==='schleife'?4:1;
    const vorlauf=modus==='beispiel'&&!einzaehlen?0:16;
    const ereignisse=[],abschnitte=[],schritte=vorlauf+laenge*runden;
    const tick=(t,akzent)=>ereignisse.push({zeit:t*step,schlag:akzent?'accent':'click',pegel:.6});
    for(let t=0;t<vorlauf;t+=4)tick(t,t===0);
    for(let r=0;r<runden;r++){
      const antwort=modus==='antwort'&&r===1;
      folgen.forEach((bar,j)=>{
        const offset=vorlauf+r*laenge+16*j;
        abschnitte.push({offset,bar,antwort,runde:r+1});
        for(let i=0;i<16;i+=4){
          if(klick==='alle'||klick==='24'&&i%8===4||klick==='eins'&&i===0||
            klick==='luecke'&&(folgen.length>1?j%2===0:r%2===0))tick(offset+i,i===0);
        }
        if(begleitung)for(const n of u.takte[bar].begleitung||[]){
          ereignisse.push({begleitung:true,zeit:(offset+n.i)*step,bis:(offset+n.i+n.dauer)*step,
            griff:n.griff,pegel:n.pegel,anschlag:.74});
        }
        if(antwort||ohneMich)return;
        const felder=taktDaten(u,bar);
        felder.forEach((feld,i)=>{
          const auswahl=feld.filter(x=>stimme(x,spur));
          for(const x of auswahl){
            const zeit=(offset+i)*step;
            if(x.schlag)ereignisse.push({zeit,schlag:x.schlag,pegel:x.pegel});
            else ereignisse.push({zeit,griff:[[x.nr,x.bund]],bis:(offset+x.bis)*step,
              pegel:x.pegel/Math.sqrt(auswahl.length),anschlag:x.pegel,plektrum:u.id.startsWith('solo-')});
          }
        });
      });
    }
    return {ereignisse:ereignisse.sort((a,b)=>a.zeit-b.zeit),abschnitte,step,dauer:schritte*step,vorlauf};
  }
  function pruefung(u,takt){
    const bars=auswahl(u,takt),felder=bars.flatMap(i=>taktDaten(u,i));
    const pattern=felder.map(f=>f[0]?.schlag||(f.length?'0':'.')).join('');
    const anzeige={felder:felder.map(f=>!f.length?'·':f[0].schlag||(f.length===1?String(f[0].bund):'●')),takte:bars.map(i=>u.takte[i].akkord)};
    return {pattern,anzeige,steps:16,firstBar:bars[0]+1};
  }
  function bilanziere({result,extra,exact,bpm},start=1){
    const getroffen=result.filter(n=>Number.isFinite(n.delta));
    const genau=getroffen.filter(n=>Math.abs(n.delta)<=exact).length;
    const wert=genau/(result.length+extra.length);
    const problem=result.find(n=>n.delta===null)||getroffen.filter(n=>Math.abs(n.delta)>exact).sort((a,b)=>Math.abs(b.delta)-Math.abs(a.delta))[0];
    const bar=problem&&start+Math.floor(problem.index/16);
    const ort=problem?'Takt '+bar+', Schlag '+zaehlzeit(problem.index%16):'';
    const rat=problem?ort+(problem.delta===null?' fehlt.': ' war '+Math.round(Math.abs(problem.delta)*1000)+' ms zu '+(problem.delta<0?'früh.':'spät.')):
      extra.length?'Achte auf '+extra.length+(extra.length===1?' zusätzlichen Anschlag.':' zusätzliche Anschläge.'):'Alle Einsätze im Zeitfenster.';
    const messbar=getroffen.length>=Math.min(3,result.length);
    const sitzt=messbar&&wert>=.9;
    return {messbar,sitzt,prozent:Math.round(100*wert),bar,
      tempo:sitzt?Math.min(bpm+4,140):Math.max(36,bpm-6),
      message:!messbar?'Zu wenige klare Anschläge. Spiele einzeln und nutze Kopfhörer.':
        genau+' von '+result.length+' in ±'+Math.round(exact*1000)+' ms. '+rat};
  }
  // Die gesamte Aufnahme muss messbar sein. Danach jeden Takt einzeln
  // werten, auch wenn z. B. im Schlusstakt nur ein Einsatz vorgesehen ist.
  // bars enthält die absoluten Taktindizes, Beatcheck zählt ab der Auswahl.
  function taktBilanz(d,bars){
    const messbar=bilanziere(d).messbar,step=15/d.bpm;
    // Dieselbe nächste Rasterzelle wie die Plusmarke im Timing-Test.
    const zusatz=d.extra.map(t=>Math.max(0,Math.min(bars.length*16-1,Math.round(t/step))));
    let fokus=null,schwaechster=.9;
    const takte=bars.map((bar,n)=>{
      const hier=i=>Math.floor(i/16)===n;
      const soll=d.result.filter(x=>hier(x.index)),plus=zusatz.filter(hier);
      const gesamt=soll.length,extra=plus.length;
      const genau=soll.filter(x=>Number.isFinite(x.delta)&&Math.abs(x.delta)<=d.exact).length;
      const anteil=genau/(gesamt+extra||1);
      // Den niedrigsten ungerundeten Anteil wählen, bei Gleichstand den
      // früheren Takt. Erst Lücken, dann grösste Abweichung, dann Zusätze.
      if(messbar&&anteil<schwaechster&&gesamt+extra){
        schwaechster=anteil;
        const fehler=soll.find(x=>x.delta===null)||soll.filter(x=>Math.abs(x.delta)>d.exact)
          .sort((a,b)=>Math.abs(b.delta)-Math.abs(a.delta))[0];
        const grund=!fehler?'extra':fehler.delta===null?'fehlt':fehler.delta<0?'frueh':'spaet';
        fokus={bar,i:(fehler?.index??plus[0])%16,grund,delta:fehler?.delta??null};
      }
      return {bar,prozent:Math.round(100*anteil),sitzt:messbar&&anteil>=.9,gesamt,genau,extra};
    });
    return {takte,fokus,sitzt:takte.length>0&&takte.every(t=>t.sitzt)};
  }
  const api=Object.freeze({klang,zahlen,zaehlzeit,ton,taktDaten,stimme,auswahl,ablauf,pruefung,bilanziere,taktBilanz});
  g.StudienPlan=api;
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
})(globalThis);
