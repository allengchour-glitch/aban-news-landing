// Alle Saiteinsätze und das Plektrum folgen der hörbaren Web-Audio-Uhr.
window.FokusBild=(()=>{
'use strict';
const {formen,istBeat,fingerbild}=FokusPlan;
const posen=new Map();
function haltung(k,form){
 const key=form||k;
 if(!posen.has(key))posen.set(key,Links.pose(key,key,1));
 return posen.get(key);
}
// Der dritte Bund der H-Saite wird mit dem Ringfinger gezogen. Die beiden
// Stützfinger bewegen sich mit. Das Zeitprofil entspricht der Tonhöhenkurve.
function ziehen(h,seit){
 if(!h?.farbton)return 0;
 const t=Math.max(0,Math.min(1,seit/Math.max(.05,h.bis-h.zeit-.03)));
 const u=Math.min(1,Math.max(0,(t-.12)/.46));
 return h.farbton==='bend'?.62*u*u*(3-2*u):.15*Math.min(1,t*6)*Math.sin(Math.PI*6*t)**2;
}
function stützen(zug){
 const ziele=[1,2,3,4].map(b=>{
   if(b===4)return {x:55.1,y:-1.12,z:2.2,breite:0};
   const x=64.8*2**(-b/12)+.75;
   return {x,y:-1.5*(1.10-.40*x/64.8)+zug,z:1.14,breite:0};
 });
 return Links.etude({dx:0,dy:0,ziele});
}
function start(){
 const el=document.getElementById('fBild'),status=document.getElementById('fModell');
 let szene,raf,letztes=-Infinity,flug=null,modus='lehrer',griff='Em',mund=null,hoert=false,freude=-10;
 const still=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const ring=document.getElementById('fTreffer');
 let technik;
 let emForm='EmFrei',aufsetzen=null,ziel=null,position=null,gespielt=null;
 function markiere(ton,greifhand=false){
   ziel=ton;position=null;ring.hidden=true;neu();
   ring.textContent=ton?.plektrum?(ton.auf?'↑':'↓'):'';
   if(!ton?.griff)return;
   const nr=ton.griff[0][0];
   if(ton.plektrum)position=Rechts.plektrumOrt(nr);
   else if(greifhand){
     const digit=(emForm==='EmZeige'?0:1)+(nr===4?1:0);
     position=Links.druckpunkt(haltung('Em',emForm),digit);
   }else position=Rechts.kontakt(ton.finger,nr);
 }
 function zielpunkt(projekt){
   const x=position,nr=ziel.griff[0][0];
   const [u,v]=projekt(x,(nr-3.5)*(1.10-.40*x/64.8),1.14);
   ring.style.left=(u*100)+'%';ring.style.top=(v*100)+'%';ring.hidden=false;
 }
 function licht(klang,plan,vor,seit){
   // Der aktuelle Anschlag sitzt im Tiefenraum der Saite, auch wenn
   // gleich davor ein Finger auf derselben Saite war.
   if(!ziel?.griff){
     if(!plan||vor?.griff?.length!==1||seit>=.55)return;
     const [nr,bund]=vor.griff[0];
     const spur={saiten:Array(6).fill(0),bund:Array(6).fill(0)};
     spur.saiten[nr-1]=Math.max(0,1-(seit/.55)**2);
     spur.bund[nr-1]=bund;
     return spur;
   }
   const spur={saiten:Array(6).fill(0),bund:Array(6).fill(0)};
   for(const [nr,bund] of ziel.griff){
     const ton=klang.find(k=>k.nr===nr);
     const grund=ziel.finger ? .86 : .28;
     spur.saiten[nr-1]=ton?grund+(1-grund)*Math.exp(-ton.alter*7):grund;
     spur.bund[nr-1]=bund;
   }
   return spur;
 }
 const form=k=>k==='Em'?emForm:k==='frei'||k==='A2'?k+emForm:formen[k]||k;
 function greifen(k,art){
   technik=art;
   if(k===griff&&aufsetzen)return;
   const von=griff;
   const wechsel=von!==k&&von!=='M'&&k!=='M'&&!['tap','bend','vibrato'].includes(art);
   aufsetzen=wechsel&&!still&&!flug?{von,ab:performance.now()}:null;
   griff=k;neu();
 }
 function aus(){
   window.removeEventListener("resize",neu);cancelAnimationFrame(raf);szene?.freigeben();szene=null;
 }
 function frame(ms){
   if(!szene)return;
   raf=requestAnimationFrame(frame);
   if(document.hidden||ms-letztes<(flug||aufsetzen?15:mund?.spricht?30:still?Infinity:62)&&letztes!==-Infinity)return;
   letztes=ms;
   try{
    const t=ms/1000,p=flug?.plan,zeit=flug?Sound.audible()-flug.start:0;
    const talk=!!mund?.spricht,jaw=mund?.mund()||0;
    let hand,arm,klang=[],seit=10,rest=10,vor,danach;
    const art=p?p.technik:technik;
    const tap=art==='tap',ziehenAn=art==='bend'||art==='vibrato';
    const sicht=tap?'rechts':ziehenAn?'links':modus;
    // Die rechte Hand bleibt beim Tapping über dem Hals. Der Zeigefinger
    // trifft D2, der Daumen zupft die offene Saite neben dem Sattel.
    const versatz=tap?64.8*2**(-2/12)+.75-Rechts.kontakt('i',4):0;
    const speed=p ? .5/p.step : 1;
    let zielgriff=griff;
    if(p){
      const idx=p.hits.findIndex(h=>h.zeit>zeit);
      vor=p.hits[idx===-1?p.hits.length-1:idx-1];
      danach=p.hits[idx];
      if(vor)seit=zeit-vor.zeit;
      if(danach)rest=danach.zeit-zeit;
      zielgriff=vor?.chord||p.bars[0];
      for(const h of p.hits){
        const alter=zeit-h.zeit;
        if(alter<0)break;
        if(alter>1.25)continue;
        h.griff?.forEach(([nr,bund],j)=>{
          const ab=j*.015/(h.tempo||1);
          if(alter>=ab&&zeit<h.enden[nr])klang.push({nr,bund,alter:alter-ab,kraft:h.pegel,
            kontakt:h.finger?(tap?Rechts.kontakt(h.finger,nr)+versatz:Rechts.kontakt(h.finger,nr)):h.plektrum?Rechts.plektrumOrt(nr):undefined,
            richtung:h.finger&&h.finger!=='p'||h.auf?1:-1});
        });
      }
    }
    const perc=istBeat(p?.typ);
    const einzeln=p?.einzeln?zeit-p.hits[0].zeit:undefined;
    if(perc)zielgriff='M';
    const von=form(zielgriff),nach=form(danach?.chord);
    // Den vorigen Anschlag ausspielen lassen, auch bei kurzen Achteln.
    // Sobald die nächste Saite erklingt, steht der Griff vollständig.
    const dauer=vor&&danach?Math.min(.22,.72*(danach.zeit-vor.zeit)):.22;
    const wechsel=!perc&&nach&&von&&nach!==von&&rest<dauer;
    // Ein kurzer Vorlauf beschleunigt die noch fehlende Bewegung.
    // Bild und Markierungen benutzen dabei immer dieselbe Phase.
    if(aufsetzen&&(zielgriff!==griff||vor||wechsel||ms-aufsetzen.ab>=340))aufsetzen=null;
    const seitStart=aufsetzen?Math.max(0,ms-aufsetzen.ab):0;
    const aufZeit=Math.max(1,Math.min(340,seitStart+1000*rest));
    const anteil=aufsetzen?Math.min(1,seitStart/aufZeit):wechsel?1-rest/dauer:0;
    gespielt=p?zielgriff:null;
    const zug=ziehenAn&&!still?ziehen(vor,seit):0;
    if(ziehenAn)arm=stützen(zug);
    else if(tap)arm=haltung('frei',form('frei'));
    else if(aufsetzen)arm=Links.pose(form(aufsetzen.von),von,anteil);
    else arm=wechsel?Links.pose(von,nach,anteil):haltung(zielgriff,von);
    // Beim Erklären bleibt die Anschlaghand in Bereitschaft. In der
    // Einzelschleife kehrt sie auf demselben Weg zur nächsten Saite zurück.
    const einzelnZiel=modus==='rechts'&&ziel?.griff?.length===1;
    if(!p&&tap)hand=Rechts.etude([{finger:'i',nr:4,alter:-.083}]);
    else if(!p&&einzelnZiel&&ziel.finger)hand=Rechts.etude([{finger:ziel.finger,nr:ziel.griff[0][0],alter:-.105}]);
    else if(!p&&einzelnZiel&&ziel.plektrum)hand=Rechts.plektrum(null,ziel.strich,10,.085);
    else if(!p||perc||vor?.schlag&&seit<.20||danach?.schlag&&rest<.18)hand=Rechts.pose(vor?.schlag,danach?.schlag,seit,rest,speed);
    else if(p.technik==='hybrid'&&(vor?.plektrum&&seit<.16||danach?.plektrum&&rest<.13)){
      hand=Rechts.plektrum(vor?.strich,danach?.strich,seit,rest);
    }else if(p.typ==='zupfen'){
      hand=Rechts.etude(p.hits.filter(h=>h.finger&&Math.abs(zeit-h.zeit)<.5).map(h=>({finger:h.finger,nr:h.griff[0][0],kraft:h.pegel,alter:zeit-h.zeit})),einzelnZiel?undefined:einzeln);
      if(einzelnZiel&&einzeln!=null&&(einzeln<-.105||einzeln>.19)){
        const ton=ziel;
        const anlegen=einzeln<0?1:Math.min(1,(einzeln-.19)/.28);
        const weg=-.31+.205*anlegen*anlegen*(3-2*anlegen);
        const bereit=Rechts.etude([{finger:ton.finger,nr:ton.griff[0][0],alter:weg}]);
        if(einzeln<0||einzeln>=.47)hand=bereit;
        else{
          const t=anlegen*anlegen*(3-2*anlegen);
          for(let i=0;i<hand.length;i++)hand[i]+=(bereit[i]-hand[i])*t;
        }
      }
    }else if(einzelnZiel&&p.einzeln&&p.hits[0].plektrum){
      const strich=p.hits[0].strich;
      hand=Rechts.plektrum(vor?.strich,strich,seit*.3,vor?Math.max(.085,.68-seit*.3):rest*.3);
    }else hand=Rechts.plektrum(vor?.strich,danach?.strich,seit*(vor?.tempo||1),rest*(danach?.tempo||1),einzeln);
    const f=Math.max(0,1-(t-freude)/2),accent=seit<.36?Math.sin(Math.min(1,seit/.18)*Math.PI):0;
    if(tap){
      const y=-.5*.40*versatz/64.8;
      for(let i=0;i<hand.length;i+=3){hand[i]+=versatz;hand[i+1]+=y}
    }
    const zeige=emForm==='EmZeige';
    const griffInfo=tap||ziehenAn||perc||zielgriff==='M'?null:{
      name:aufsetzen?.von||zielgriff,naechster:aufsetzen?zielgriff:wechsel?danach.chord:null,anteil,zeige
    };
    const einzel=ziel?.griff||vor?.griff;
    if(griffInfo&&einzel?.length===1){
      const [nr,bund]=einzel[0],bild=fingerbild(zielgriff==='A2'?'Em':zielgriff,zeige);
      Object.assign(griffInfo,{string:nr,fret:bund,finger:bund&&Number(bild?.[6-nr])||0});
    }
    szene.stunde(sicht,hand,arm,{griffInfo,saitenzug:zug,time:t,motionTime:t,einzelstunde:true,beat:zeit*speed,speed,listen:hoert,
      tonspur:licht(klang,p,vor,seit),griffProjektion:position!=null?zielpunkt:null,
      idle:!p&&!talk,playing:!!p,reduce:still,continuous:true,talk,accent,stress:jaw,jaw,round:jaw*(.35+.25*Math.sin(11*t)),
      fv:0,tongue:0,closed:0,wide:jaw*(.25+.17*Math.cos(19*t)),...mund?.lippen?.(),reaction:f,klang,
      reaktion:f?{lachen:f,nick:Math.sin(f*Math.PI*4)*f*.66,seite:1,ermutigen:0}:null,
      anweisung:talk?{lift:jaw*.4,nick:jaw*.53,focus:0}:null,
      handblick:tap?{yaw:-.70,pitch:-.28,mitte:[57,.2,2],breite:23,hoehe:17}:modus==='rechts'&&!perc&&p?.typ!=='spanisch'?
        (p?.typ==='zupfen'||einzelnZiel||p?.hits?.[0]?.griff?.length===1?
          {yaw:-.64,pitch:-.105,mitte:[11.7,-2.25,2.25],breite:25,hoehe:19}:
          {yaw:-.59,pitch:-.20,mitte:[12,.3,2],breite:24,hoehe:18}):null,
      makro:sicht!=='lehrer',impact:vor?.schlag||null,since:seit});
    status.hidden=true;
   }catch(err){console.warn('Daniel – Darstellung',err);aus();ersatz()}
 }
 function ersatz(){ring.hidden=true;status.hidden=false;status.textContent='Standbild · 3D ist hier nicht verfügbar'}
 const neu=()=>{letztes=-Infinity};window.addEventListener("resize",neu);
 try{szene=Handbild.griffplatz(el)}catch{}
 if(szene)frame(performance.now());else ersatz();
 return {aus, markiere, emZeige:b=>{emForm=b?'EmZeige':'EmFrei';neu()},
  sprechen:v=>mund=v, griff:greifen,kamera:k=>{
    if(!still&&ziel&&modus!==k)el.querySelector('#nah')?.animate([{opacity:.44},{opacity:1}],{duration:245,easing:'ease-out'});
    modus=k;neu();
  },
  zuhoeren:b=>{hoert=b}, spielen:(plan,start)=>{
    // Nach dem letzten Takt den Ausgangsgriff wieder vorbereiten.
    if(!plan&&gespielt&&gespielt!==griff&&!still&&gespielt!=='M'&&griff!=='M'){
      aufsetzen={von:gespielt,ab:performance.now()};
    }
    gespielt=null;flug=plan?{plan,start}:null;neu();
  },
  freuen:()=>{freude=performance.now()/1000}};
}
return {start};
})();
