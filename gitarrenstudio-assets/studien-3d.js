/* Dieselben Sechzehntel und Haltezeiten wie im Audio. Saiten 1–6,
   Greiffinger 1–4, 0 ist leer. Alle Zeiten intern im Originaltempo. */
(function(g){
'use strict';
const P=g.StudienPlan,saetze={...g.SatzFinger,...g.SatzSolo,...g.SatzHarmonie};
const fret=b=>64.8*2**(-b/12),saite=(nr,x)=>(nr-3.5)*(1.10-.40*x/64.8);
const radius=[0,.05,.056,.065,.072,.08,.085];
const mix=(a,b,t)=>a+(b-a)*t,clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
const weich=t=>{t=clamp(t,0,1);return t*t*(3-2*t)};
const basis=[62.15,59.8,57.28,55.15];
function takt(u,bar){
  const felder=P.taktDaten(u,bar);
  const satz=u.takte[bar].satz||saetze[u.id]?.[bar];
  if(!satz)return felder;
  const paare=Array.from({length:16},()=>[]);
  u.takte[bar].noten.forEach(([i,noten],j)=>{
    const s=satz[j];
    if(s.length!==noten.split(/\s+/).length*2)throw Error('Fingersatz '+u.id);
    for(let k=0;k<s.length;k+=2)paare[i].push({d:+s[k],finger:s[k+1]});
  });
  return felder.map((f,i)=>f.map((x,j)=>({...x,...paare[i][j]})));
}
function planen(u,plan,spur='alle'){
  const {step,abschnitte}=plan,solo=u.id.startsWith('solo-'),perc=u.id.startsWith('perc-');
  const takte=[],noten=[],lagen=[],griffe=[[],[],[],[]];
  const erlaubt=x=>spur==='bass'?x.nr>=4:spur==='hoch'?x.nr<=3:spur!=='kern'||x.schlag!=='g';
  for(const {offset,bar,antwort} of abschnitte){
    if(antwort)continue;
    takte[bar]??=takt(u,bar);
    for(let i=0;i<16;i++)for(const x of takte[bar][i]){
      if(!erlaubt(x))continue;
      const n={...x,bar,zeit:(offset+i)*step,ende:(offset+(x.bis??i+1))*step};
      noten.push(n);
      if(!x.d)continue;
      const liste=griffe[x.d-1],p=liste.at(-1);
      // Ein über mehrere Saiten gehaltener Finger bekommt einen Griff,
      // auch wenn der Daumen zuerst die Bassnote spielt.
      if(p&&p.bund===x.bund&&(p.ende>n.zeit+1e-6||p.ende>=n.zeit-1e-6&&p.nrs.includes(x.nr))){
        if(!p.nrs.includes(x.nr))p.nrs.push(x.nr);
        p.ende=Math.max(p.ende,n.ende);
      }else liste.push({...n,nrs:[x.nr]});
    }
  }
  const alle=griffe.flat();
  for(const a of alle){
    const eng=alle.filter(b=>b.bund===a.bund&&b.d!==a.d&&b.zeit<a.ende+.16&&b.ende>a.zeit-.16);
    const rechts=eng.some(b=>b.d<a.d),links=eng.some(b=>b.d>a.d);
    const frei=fret(a.bund-1)-fret(a.bund);
    a.x=fret(a.bund)+(rechts&&links?frei*.47:rechts?.42:links?frei-.53:Math.min(.85,frei*.36));
    const lo=Math.min(...a.nrs),hi=Math.max(...a.nrs);
    a.y=saite((lo+hi)/2,a.x);a.breite=hi-lo;a.z=1.075+radius[hi];
  }
  // Die Handwurzel folgt der Lage des halben Takts. Lagenwechsel sind
  // vor dem neuen Anschlag beendet. Liegetöne bleiben dabei ortsfest.
  for(const {offset,antwort} of abschnitte){
    if(antwort)continue;
    for(let i=0;i<16;i+=8){
      const vorzug=k=>k===8&&noten.filter(n=>n.zeit===(offset+7)*step).length>=3?1:0;
      const zeit=(offset+i-vorzug(i))*step;
      const block=alle.filter(a=>a.zeit<(offset+i+8-vorzug(i+8))*step-1e-6&&a.ende>zeit+1e-6);
      if(!block.length)continue;
      const diff=block.map(a=>a.x-basis[a.d-1]);
      const dx=clamp((Math.max(...diff)+Math.min(...diff))/2,-26,.45);
      const hoehe=clamp(Math.max(...block.map(a=>{
        const x=a.x-dx-basis[a.d-1];
        return a.d===4?a.y+.68+.19*x*x:a.y-(a.d===3?1.37:1.73)+.09*x*x;
      })),-.79,2.35);
      const dy=Math.min(hoehe,.28);
      // Am letzten Anschlag bleibt das Handgelenk noch in der alten Lage.
      // Den freien Weg in einer Pause für den Lagenwechsel ausnutzen.
      const alt=lagen.at(-1);
      const ende=zeit-Math.min(.016,step*.10);
      const sprung=alt?Math.hypot(dx-alt.dx,hoehe-alt.dy-alt.roll):0;
      const letzte=noten.findLast(n=>n.zeit<zeit-1e-6)?.zeit??-Infinity;
      const beginn=Math.max(letzte+step*.22,ende-Math.min(.32,.117+.029*sprung));
      lagen.push({zeit,dx,dy,roll:hoehe-dy,beginn,ende,sprung});
    }
  }
  const film={noten,griffe,lagen,step,perc,solo,bpm:15/step};
  for(const liste of griffe)for(let i=0;i<liste.length;i++){
    const a=liste[i],b=liste[i+1];
    // Auch bei wiederholt gezupften Tönen erst nach dem letzten Anschlag lösen.
    const letzte=noten.findLast(n=>n.zeit<a.ende-1e-6).zeit;
    const wechsel=lagen.find(l=>l.sprung>.04&&l.beginn<a.ende&&l.zeit>=a.ende-1e-6);
    const abstand=b?Math.hypot(a.x-b.x,a.y-b.y):0;
    const nahe=b&&abstand<.01&&a.breite===b.breite&&b.zeit-a.ende<=.24&&
      !noten.some(n=>n.zeit>=a.ende-1e-6&&n.zeit<b.zeit-1e-6&&a.nrs.includes(n.nr));
    const weg=nahe?.065:Math.min(.185,.072+abstand*.015);
    a.hub=nahe?.095:Math.min(.52,.26+.04*abstand+.017*a.d);
    a.an=a.zeit-Math.min(.018-.002*a.d,step*.10);
    a.ab=Math.max(letzte+step*.14,Math.min(a.ende-.046,
      b?b.zeit-weg-.016:Infinity,wechsel?wechsel.beginn-.024:Infinity));
    a.start=relativ(a,handlage(film,a.ab));
    a.ziel=relativ(a,handlage(film,a.an));
  }
  return film;
}
// x und y bei freien Fingern relativ zur Handwurzel. Die Achsen folgen
// derselben Drehung wie die Gelenke im Hautnetz von Links.etude.
const facher=[.02,.285,.61,.93];
function relativ(a,l){
  return {x:a.x-l.dx,y:a.y-l.dy-facher[a.d-1]*l.roll,z:a.z,breite:a.breite};
}
function handlage(plan,t){
  let l=plan.lagen[0]||{dx:-.5,dy:-.4,roll:0};
  for(const b of plan.lagen){
    if(t>=b.ende){l=b;continue}
    if(t<=b.beginn)break;
    const f=weich((t-b.beginn)/(b.ende-b.beginn));
    return {dx:mix(l.dx,b.dx,f),dy:mix(l.dy,b.dy,f),roll:mix(l.roll,b.roll,f)};
  }
  return l;
}
function ziel(plan,t){
  const {dx,dy,roll}=handlage(plan,t);
  const frei=[0,0,0,0];
  const ziele=plan.griffe.map((liste,d)=>{
    const i=liste.findIndex(a=>a.zeit>t+1e-7);
    const a=liste[i===-1?liste.length-1:i-1],b=liste[i];
    if(a&&t<=a.ab)return a;
    if(b&&t>=b.an)return b;
    const ab=a?.ab??-Infinity,an=b?.an??Infinity;
    const ruhe={x:basis[d],y:[.1,.25,-.03,-.96][d],z:1.65+d*.07,breite:0};
    const von=a?.start||ruhe,zu=b?.ziel||ruhe;
    // Erst abheben, dann die Saite wechseln und senkrecht landen.
    // Lange Pausen und die Ränder des Stücks führen in die Ruhehaltung.
    const dauer=an-ab,rand=Math.min(.034,dauer*.19);
    const hoch=weich((t-ab)/Math.min(.087,dauer*.42)),runter=weich((an-t)/Math.min(.094,dauer*.44));
    const pause=weich((dauer-.16)/.46)*weich((t-ab)/.28)*weich((an-t)/.26);
    const u=!a?1:!b?0:weich((t-Math.max(ab+rand,an-.32))/(Math.min(dauer-rand,.32)-rand));
    const punkt=k=>mix(mix(von[k],zu[k],u),ruhe[k],pause);
    frei[d]=weich(hoch*runter*1.6);
    const z=punkt('z')+(a?.hub??.35)*hoch*runter*(1-pause);
    return {x:punkt('x')+dx,y:punkt('y')+dy+roll*facher[d],z,breite:punkt('breite')*(1-hoch*runter)};
  });
  // Freie Kuppen weichen gehaltenen Griffen aus. Druckpunkte bleiben fest.
  for(let r=0;r<3;r++)for(let d=1;d<4;d++){
    const a=ziele[d-1],b=ziele[d],sum=frei[d-1]+frei[d];
    if(!sum)continue;
    const platz=Math.sqrt(Math.max(.72**2,1.22**2-(a.y-b.y)**2-(a.z-b.z)**2));
    const weg=Math.max(0,platz-a.x+b.x)/Math.max(1,sum);
    if(frei[d-1])a.x+=weg*frei[d-1];
    if(frei[d])b.x-=weg*frei[d];
  }
  // Fehlt zwischen zwei stehenden Fingern der Platz, den freien Finger
  // einziehen, statt ihn durch eine benachbarte Kuppe zu schieben.
  for(let d=1;d<=2;d++)if(frei[d]){
    const a=ziele[d-1],b=ziele[d+1],k=ziele[d];
    const eng=weich((2.45-a.x+b.x)/.95)*frei[d];
    k.x=mix(k.x,(a.x+b.x)/2,eng);
    k.z+=.48*eng;
  }
  // Der kurze kleine Finger kann im gestreckten Zustand nicht gleichzeitig
  // hoch über die Saiten und weit zur Bassseite reichen.
  const k=ziele[3];
  if(frei[3]){
    const r=clamp(k.x-dx-basis[3],-2.82,2.82);
    k.x=basis[3]+dx+r;
    k.y=Math.min(k.y,dy+facher[3]*roll-.52-.195*r*r-.75*Math.max(0,k.z-1.16));
  }
  return {dx,dy,roll,ziele};
}
// Länge des schwingenden Abschnitts und Auslenkung basieren auf demselben
// Anschlagpunkt wie der Finger. Pro Kombination einmal am Hautnetz messen.
const orte=new Map();
function ort(n){
  const key=n.finger+n.nr;
  if(!orte.has(key)){
    const v='ud'.includes(n.finger)?
      g.Rechts.plektrum({von:n.nr,bis:n.nr,auf:n.finger==='u'},null,0,10).plektrum.spitze[0]:
      g.Rechts.etude([{nr:n.nr,finger:n.finger,alter:0}]).kontakte[0].x;
    orte.set(key,v);
  }
  return orte.get(key);
}
function treffer(blick,links,aktiv,aktuell){
  const rechts=blick==='rechts';
  const liste=[];
  for(const n of rechts?aktuell:aktiv){
    if(!n.nr||!rechts&&(!n.d||links.kuppen[n.d-1].z>1.23))continue;
    const x=rechts?ort(n):links.kuppen[n.d-1].x;
    const zeichen=rechts?({u:'↑',d:'↓'}[n.finger]||n.finger):String(n.d);
    liste.push({x,y:saite(n.nr,x),z:1.10+radius[n.nr],zeichen,leise:!aktuell.includes(n)});
  }
  return liste;
}
function haende(plan,t,blind=false,einzelsaite=0){
  const {step,solo,perc,bpm}=plan;
  // Beim Zerlegen bleibt der ganze Griff liegen. Nur die Zielsaite wird angezupft.
  const noten=einzelsaite?plan.noten.filter(n=>n.nr===einzelsaite):plan.noten;
  const idx=noten.findIndex(n=>n.zeit>t+1e-7);
  const vor=noten[idx===-1?noten.length-1:idx-1],nach=noten[idx];
  const seit=vor?Math.max(0,t-vor.zeit):10,rest=nach?nach.zeit-t:10;
  const links=blind?g.Links.pose('R','R',1):perc?g.Links.pose('M','M',1,0,.25*Math.sin(t*4)):g.Links.etude(ziel(plan,t));
  let rechts,snap;
  if(blind)rechts=g.Rechts.pose(null,null,10,10);
  else if(perc){
    const r=g.SatzSchlag(vor?.schlag,nach?.schlag,seit,rest,bpm/60);
    rechts=r.hand;snap=r.snap;
  }else if(solo){
    const pick=n=>n?{von:n.nr,bis:n.nr,auf:n.finger==='u'}:null;
    rechts=g.Rechts.plektrum(pick(vor),pick(nach),seit,rest);
  }else{
    rechts=g.Rechts.etude(noten.filter(n=>Math.abs(t-n.zeit)<=.65).map(n=>({nr:n.nr,finger:n.finger,alter:t-n.zeit,kraft:n.pegel})));
  }
  const aktiv=blind?[]:noten.filter(n=>t>=n.zeit-1e-7&&t<n.ende-1e-7);
  const aktuell=aktiv.filter(n=>n.zeit===vor?.zeit&&seit<step-1e-7);
  const klang=[],tonspur={saiten:[],bund:[]};
  for(const n of aktiv){
    if(!n.nr)continue;
    klang.push({nr:n.nr,bund:n.bund,alter:Math.max(0,t-n.zeit),solo:true,kraft:n.pegel,kontakt:ort(n),richtung:n.finger==='p'||n.finger==='d'?-1:1});
    tonspur.bund[n.nr-1]=n.bund;tonspur.saiten[n.nr-1]=aktuell.includes(n)?1:.32;
  }
  const impuls=blind?0:(vor?.pegel||0)*Math.exp(-seit*10);
  // Der Blick nimmt den nächsten Lagenwechsel vorweg. Ein Akkord
  // löst auch dann nur ein Nicken aus, wenn vier Finger gleichzeitig zupfen.
  let lage=0,gewicht=0,spannung=0,nicken=0,letzteZeit;
  for(const n of noten){
    const dt=t-n.zeit;
    if(blind||dt<-.55||dt>.5)continue;
    const w=weich((dt+.55)/.4)*weich((.5-dt)/.4)*n.pegel;
    lage+=w*(perc?(n.schlag==='K'?-.82:-.49):n.bund?.93-.054*n.bund:.22);
    gewicht+=w;
    if(n.zeit===letzteZeit)continue;
    letzteZeit=n.zeit;
    const kraft=n.schlag==='g'?0:n.pegel*(n.i%4===0?.8:.14);
    nicken+=kraft*(Math.exp(-(((dt-.065)/.16)**2))-.42*Math.exp(-(((dt+.125)/.12)**2)));
  }
  if(!blind&&nach?.bund&&vor?.bund)spannung=Math.min(1,Math.abs(nach.bund-vor.bund)/4)*Math.max(0,1-rest*4);
  const bewegung={ort:gewicht>0?lage/gewicht:0,gewicht:weich(gewicht/.5),
    atmen:Math.min(1,rest/.72)*weich(seit/.25),anlauf:Math.max(0,1-rest*6),spannung,
    impuls:Math.tanh(nicken),gruppe:blind?0:Math.max(.12,1-Math.min(seit,rest)/.7)};
  const options={bewegung,time:t,motionTime:t,beat:t*bpm/60,speed:bpm/60,playing:!blind,idle:blind,
    accent:impuls,vorgriff:Math.max(0,1-rest*6),klang,tonspur,snap,
    solo,impact:blind?null:vor?.schlag,since:seit,snapLesson:perc&&noten.some(n=>n.schlag==='X'),
    handblick:perc?null:{yaw:-.48,pitch:-.26,mitte:[12,.1,1.4],breite:18,hoehe:11}};
  return {links,rechts,aktuell,aktiv,options};
}
g.StudienHand={planen,haende,ziel,takt,treffer};
})(globalThis);
