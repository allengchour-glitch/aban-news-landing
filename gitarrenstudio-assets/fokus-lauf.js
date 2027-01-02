// Laufende Tabulatur. Das hörbare Signal gibt die Zeit vor, auch beim
// Einzählen, beim Vorspielen in Zeitlupe und bei einem Rücksprung.
window.DanielLauf=(()=>{
 'use strict';
 const saiten=' eHGDAE',offen=[0,4,11,7,2,9,4];
 const namen=['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'];
 const trommel={K:['Kick',3],N:['Snare',1],T:['Tap',1],g:['Leise',1],S:['Slap',2]};
 const finger={p:'Daumen',i:'Zeigefinger',m:'Mittelfinger',a:'Ringfinger'};
 const grenze=(n,a,b)=>Math.min(b,Math.max(a,n));
 const ruhig=window.matchMedia?.('(prefers-reduced-motion: reduce)');
 const tinte='#112f29',papier='#faf7ed',gold='#ffc567',blau='#c7d9ff';
 let leinwand,beobachter,bild,folge,zeitpunkt;
 function was(h){
   if(h.schlag)return trommel[h.schlag]?.[0]||h.schlag;
   return h.finger?finger[h.finger]:h.auf?'Aufschlag':'Abschlag';
 }
 function tappen(hit){
   return folge.plan.technik==='tap'&&hit?.griff?.[0]?.[1]===2;
 }
 function feld(hit,kapo){
   if(!hit)return null;
   // Beim Streichen liegen die Anschläge wie in Sound.vorspiel bis zu
   // 15 ms pro Saite auseinander, bei langsamem Vormachen entsprechend mehr.
   const reihe=[...(hit.griff||[])];
   if(typeof hit.auf==='boolean')reihe.sort(([a],[b])=>hit.auf?a-b:b-a);
   const toene=reihe.map(([n,b],i)=>({
     n,b,name:namen[(offen[n]+b+kapo)%12],
     ab:(hit.zeit||0)+.015*i/grenze(hit.tempo||1,.25,2),
     bis:hit.enden?.[n]??hit.bis
   }));
   return {hit,toene};
 }
 function lesen({plan,kapo=0,index,folge,nachher}){
   const {hits,einzeln,step}=plan;
   // Im freien Einzelschritt nie ein Tempo oder eine Tonlänge vorgeben.
   // Nur der gewählte Ton hat einen echten Einsatz. Die übrigen sind Vorschau.
   const i=einzeln&&folge?.[index]?index:0;
   const schritte=einzeln&&folge?.[i]?folge.map(s=>s.ton||s):[];
   let felder;
   if(einzeln){
     schritte[i]=hits[0];
     if(nachher&&!schritte[i+1])schritte[i+1]=nachher;
     felder=schritte.map(h=>feld(h,+kapo));
   }else{
     felder=Array(Math.max(1,plan.pat?.length||0,Math.round((plan.dauer||0)/step))).fill(null);
     for(const h of hits)felder[Math.round(h.zeit/step)]=feld(h,+kapo);
   }
   const beat=felder.some(f=>f?.hit.schlag)&&felder.every(f=>!f||f.hit.schlag);
   return {plan,felder,i,beat,kapo:+kapo};
 }
 function beschreibung(){
   const {plan,felder,kapo,i,beat}=folge;
   const titel=beat?'Schläge':kapo?'Bünde ab Kapo '+kapo:'Tabulatur';
   const inhalt=felder.map((f,j)=>{
     if(!f)return 'Pause';
     const art=f.hit.farbton==='bend'?'Bending um einen Ganzton':
       f.hit.farbton==='vibrato'?'Vibrato':tappen(f.hit)?'Tap mit dem Zeigefinger':was(f.hit);
     const anschlag=plan.einzeln&&i===j?'Jetzt '+art:art;
     return [anschlag,...f.toene.map(t=>saiten[t.n]+' '+t.b+' ('+t.name+')')].join(', ');
   });
   return titel+'. '+inhalt.join('. ');
 }
 function text(s,x,y,f,farbe,gewicht=760){
   const {c}=bild;
   c.fillStyle=farbe;c.font=gewicht+' '+f+'px Manrope,system-ui,sans-serif';
   c.fillText(s,x,y);
 }
 function kasten(x,y,w,h,r,farbe){
   const {c}=bild;
   c.fillStyle=farbe;c.beginPath();c.roundRect(x,y,w,h,r);c.fill();
 }
 function groesse(){
   if(!leinwand)return;
   const w=leinwand.clientWidth,h=leinwand.clientHeight;
   if(!w||!h)return;
   const d=grenze(window.devicePixelRatio||1,1,3);
   leinwand.width=Math.round(w*d);leinwand.height=Math.round(h*d);
   const c=leinwand.getContext('2d');
   c.scale(leinwand.width/w,leinwand.height/h);
   c.textAlign='center';c.textBaseline='middle';
   const zeilen=folge.beat?3:6,links=folge.beat?44:grenze(w*.08,27,36);
   const oben=grenze(h*.19,16,26),ab=(h-oben-4)/zeilen;
   // Mindestens ein ganzer Takt im Blick, links Platz für den letzten Anschlag.
   const anzahl=folge.plan.einzeln?Math.min(6,Math.max(3,folge.felder.length)):
     w>=730&&folge.felder.length>8?16:grenze(folge.felder.length,4,8);
   const dx=Math.min(folge.plan.einzeln?114:anzahl<8?160:100,(w-links)/(anzahl+1.4));
   bild={c,w,h,oben,links,zeilen,ab,anzahl,dx,y:n=>oben+(n-.5)*ab};
   zeit(zeitpunkt);
 }
 function papierbahn(){
   const {c,w,h,links,oben,zeilen,ab,y}=bild;
   c.fillStyle=papier;c.fillRect(0,0,w,h);
   c.fillStyle='#ececdf';c.fillRect(0,0,w,oben-1);
   for(let n=1;n<=zeilen;n++){
     c.fillStyle='#b2b7a8';c.fillRect(links,Math.round(y(n)),w-links,1);
     const name=folge.beat?['Hoch','Saite','Tief'][n-1]:saiten[n];
     text(name,links*.5,y(n),folge.beat?11:grenze(ab*.81,10,14),'#385247');
   }
   text(folge.beat?'Puls':'TAB',links*.5,oben*.49,10,'#496358',830);
   c.fillStyle='#98a79a';c.fillRect(links,oben,1,h-oben-2);
 }
 function einsatz(x){
   const {c,h,oben,dx}=bild;
   const breite=Math.min(32,dx*.84);
   c.fillStyle='#f9d99391';c.fillRect(x-breite/2,0,breite,h);
   c.fillStyle='#ca7426';c.fillRect(x-.8,oben,1.6,h-oben);
   c.beginPath();c.moveTo(x-5,h);c.lineTo(x,h-5);c.lineTo(x+5,h);c.fill();
 }
 function schlag(j,x){
   const {oben,dx,h,c}=bild;
   const {plan,felder}=folge;
   const feld=(j+(plan.von||0))%8;
   const zahl=plan.einzeln?String(j+1):feld%2?'&':String(feld/2+1);
   if(!plan.einzeln){
     if(feld===0&&j>0){
       c.fillStyle='#61796d';c.fillRect(x-dx*.5,0,1.3,h-4);
     }
     c.fillStyle=feld%2?'#1b50440e':'#1b50441c';c.fillRect(x-.5,oben,1,h-oben);
     if(j===plan.marke){c.fillStyle='#c23d25';c.fillRect(x-dx*.43,0,dx*.86,3)}
   }
   const a=felder[j]?.hit;
   const richtung=tappen(a)?'T':a?.finger||(typeof a?.auf==='boolean'?(a.auf?'↑':'↓'):'');
   const f=grenze(oben*.66,10,14);
   text(zahl,x-(richtung?f*.44:0),oben*.5,f,zahl==='&'?'#63796d':tinte,800);
   if(richtung)text(richtung,x+f*.56,oben*.49,f,'#375397',730);
 }
 function klang(f,x,jetzt,bis){
   const {c,dx,y,ab}=bild;
   // Die Länge einer ausklingenden Saite kommt aus der Aufnahmeplanung.
   // Bei dichten Akkorden genügt ein gemeinsamer Anschlag pro Spalte.
   if(folge.plan.einzeln||!f||(f.toene.length>1&&folge.plan.hits.length>1))return;
   const hoehe=grenze(ab*.23,2,4);
   for(const t of f.toene){
     if(!Number.isFinite(t.bis)||t.bis<=jetzt)continue;
     const rechts=Math.min(bis,x+dx*(t.bis-f.hit.zeit)/folge.plan.step);
     if(rechts<=x+10)continue;
     const ton=jetzt>=t.ab?'#ce812b':'#556ba8',v=y(t.n);
     if(f.hit.farbton==='bend'){
       const ende=rechts-12,hoeher=v-ab;
       c.beginPath();c.moveTo(x,v);
       c.bezierCurveTo(x+(ende-x)*.46,v,x+(ende-x)*.4,hoeher,ende-10,hoeher);
       c.strokeStyle=ton;c.lineWidth=2;c.stroke();
       if(ende-x>54){
         c.fillStyle=ton;c.beginPath();c.moveTo(ende-14,hoeher-4);c.lineTo(ende-7,hoeher);c.lineTo(ende-14,hoeher+4);c.fill();
         text(namen[(offen[t.n]+t.b+folge.kapo+2)%12],ende+2,hoeher,grenze(ab*.9,11,15),tinte);
       }
     }else if(f.hit.farbton==='vibrato'){
       c.beginPath();c.moveTo(x,v);
       for(let j=x;j<rechts;j+=2)c.lineTo(j,v-ab*.16*(1+Math.cos((j-x)*.43)));
       c.strokeStyle=ton;c.lineWidth=2;c.stroke();
     }else{
       c.fillStyle=jetzt>=t.ab?'#ecaf54':'#b6c6ec';
       c.fillRect(x,v-hoehe*.5,rechts-x,hoehe);
     }
   }
 }
 function noten(f,x,zustand,jetzt){
   const {ab,y,dx,links}=bild;
   const {hit,toene}=f;
   const an=zustand==='an',alt=zustand==='vorbei';
   const farbe=alt?'#e4e5da':zustand==='gleich'?blau:'#d5ebe1';
   if(hit.schlag){
     const [titel,n]=trommel[hit.schlag]||['Tap',1];
     const v=y(folge.beat?n:3.5);
     const lang=dx>54,b=Math.min(dx*.88,lang?59:26),h=Math.min(25,ab*.9);
     kasten(x-b/2,v-h/2,b,h,6,an?gold:farbe);
     text(lang?titel:hit.schlag==='g'?'t':hit.schlag,x,v,lang?12:14,alt?'#5b665e':tinte,840);
     return;
   }
   for(const t of toene){
     // Die Bundnummer eines langen Tons bleibt am linken Rand stehen,
     // solange die Saite klingt. Ein neuer Einsatz hat dort immer Vorrang.
     const halten=!folge.plan.einzeln&&jetzt>=t.ab&&jetzt<t.bis&&
       (toene.length===1||folge.plan.hits.length===1);
     const rand=halten&&x<links+12;
     const aktiv=an&&(!Number.isFinite(zeitpunkt)||jetzt+1e-6>=t.ab&&!(t.bis<=jetzt));
     const a=rand?links+12:x;
     const ziffer=grenze(ab*.8,10,15);
     const solo=toene.length===1;
     const v=y(t.n),hoehe=grenze(ab-.6,10,22);
     const name=!rand&&solo&&dx>=(t.name.length===1?29:42)&&t.b<10;
     const breite=Math.min(dx*.88,name?ziffer*(t.name.length===1?2.55:3.4):t.b>9?25:20);
     const grund=aktiv?gold:halten?'#ffe3a5':alt?'#e4e5da':an?blau:farbe;
     kasten(a-breite/2,v-hoehe/2,breite,hoehe,solo?hoehe/2:4,grund);
     text(t.b,a-(name?breite*.22:0),v,ziffer,alt&&!halten?'#65746c':tinte,840);
     if(name)text(t.name,x+breite*(t.name.length===1?.21:.12),v,ziffer*.83,'#345546',700);
   }
 }
 function zeit(sekunden){
   zeitpunkt=sekunden;
   if(!bild||!folge)return;
   const {plan,felder,i}=folge;
   const {c,w,h,links,dx,anzahl}=bild;
   const still=!Number.isFinite(sekunden);
   const t=still?0:sekunden;
   const pos=plan.einzeln?i:t/plan.step;
   const j=Math.floor(pos+1e-7);
   const jetzt=still?(felder[j]?.hit.zeit||0)+.12:t;
   const fertig=!plan.einzeln&&t>=plan.dauer;
   // Bei reduzierter Bewegung stehen die Noten fest. Nur die Markierung
   // wechselt den Platz. Es bleibt dieselbe hörbare Zählzeit.
   const fest=ruhig?.matches||plan.einzeln||fertig;
   const start=fest?Math.floor(grenze(j,0,felder.length-1)/anzahl)*anzahl:pos;
   const achse=links+(fest?dx:Math.min(96,dx*1.36));
   const x=k=>achse+(k-start)*dx;
   const von=Math.max(0,Math.floor(start)-9),bis=Math.min(felder.length,Math.ceil(start+(w-achse)/dx+1));
   papierbahn();
   c.save();c.beginPath();c.rect(links+1,0,w-links-1,h);c.clip();
   if(!fertig&&(!fest||j>=0))einsatz(fest?x(j):achse);
   for(let k=von;k<bis;k++)schlag(k,x(k));
   for(let k=von;k<bis;k++)klang(felder[k],x(k),jetzt,w);
   let naechste=true;
   for(let k=von;k<bis;k++){
     const f=felder[k];
     if(!f)continue;
     const aktiv=k===j&&!fertig&&jetzt+1e-6>=(f.hit.zeit||0);
     const alt=k<j||fertig;
     const zustand=aktiv?'an':alt?'vorbei':naechste?'gleich':'danach';
     if(!alt&&!aktiv)naechste=false;
     noten(f,x(k),zustand,jetzt);
   }
   c.restore();
 }
 function aus(){
   beobachter?.disconnect();
   leinwand?.parentElement?.classList.remove('dlAktiv');
   leinwand?.parentElement?.querySelector('.dsTab')?.removeAttribute('aria-hidden');
   leinwand?.remove();
   bild=leinwand=folge=beobachter=null;zeitpunkt=undefined;
 }
 function zeigen(d={}){
   const spur=document.querySelector('#fSaiten .dsSpur');
   if(!spur||!d.plan?.hits||!(d.plan.step>0)){aus();return}
   if(leinwand?.parentElement!==spur){
     aus();
     leinwand=document.createElement('canvas');leinwand.id='fLauf';
     leinwand.setAttribute('role','img');spur.append(leinwand);
     spur.classList.add('dlAktiv');
     spur.querySelector('.dsTab')?.setAttribute('aria-hidden','true');
     if(window.ResizeObserver){
       beobachter=new ResizeObserver(groesse);
       beobachter.observe(leinwand);
     }
   }
   folge=lesen(d);zeitpunkt=undefined;
   leinwand.setAttribute('aria-label',beschreibung());groesse();
 }
 return {zeigen,zeit,aus};
})();
