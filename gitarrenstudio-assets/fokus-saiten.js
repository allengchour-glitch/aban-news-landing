// Das Griffbrett verwendet die Planzeit und die Bünde ab Sattel bzw. Kapo.
// Keine eigene Uhr. Vor- und Zurückspringen lesen immer denselben Takt.
window.DanielSaiten=(()=>{
 'use strict';
 const namen=' eHGDAE';
 const finger={p:'Daumen',i:'Zeigefinger',m:'Mittelfinger',a:'Ringfinger'};
 const schlaege={K:['Kick','Ballen am Steg',2],N:['Snare','Schlagbrett',0],T:['Tap','Fingerkuppe',0],
   g:['Leiser Tap','Holz streifen',0],S:['Slap','Daumen',1]};
 const sonder={M:'xxxxxx',frei:'000000',A2:'020000'};
 const kurz={M:'Gedämpft',frei:'Offen',A2:'A-Saite'};
 const grenze=(n,a,b)=>Math.max(a,Math.min(n,b));
 const gold='#ffca69',gruen='#91ebd3',tinte='#122b26';
 let dom,plan,griff,emZeige,kapo,step,laenge,einzeln,beat,felder,brett,tabs,t,marke,feldNr;
 function teil(tag,klasse){
   const el=document.createElement(tag);
   el.className=klasse;return el;
 }
 function aufbau(box){
   const feld=teil('div','dsSpiel'),kopf=teil('div','dsKopf');
   const griff=teil('strong','dsGriff'),kapo=teil('span','dsKapo'),info=teil('span','dsHinweis');
   const bild=teil('canvas','dsBild'),tab=teil('canvas','dsTab');
   const spur=teil('div','dsSpur'),strich=teil('i','dsStrich');
   spur.append(tab,strich);
   kopf.append(griff,kapo,info);feld.append(kopf,bild,spur);
   for(const c of [bild,tab])c.setAttribute('role','img');
   box.replaceChildren(feld);
   if(window.ResizeObserver){
     const messen=new ResizeObserver(groesse);messen.observe(bild);messen.observe(tab);
   }
   return {box,bild,tab,griff,kapo,info,strich};
 }
 function format(el,w=el.clientWidth,h=el.clientHeight){
   const d=grenze(window.devicePixelRatio||1,1,3);
   el.width=Math.round(w*d);el.height=Math.round(h*d);
   const c=el.getContext('2d');
   c.scale(el.width/w,el.height/h);
   c.textAlign='center';c.textBaseline='middle';
   return {c,w,h};
 }
 function text(c,x,y,s,f,farbe,b=700){
   c.fillStyle=farbe;c.font=b+' '+f+'px Manrope,system-ui,sans-serif';
   c.fillText(s,x,y);
 }
 function punkt(c,x,y,r,farbe){
   c.fillStyle=farbe;c.beginPath();c.arc(x,y,r,0,2*Math.PI);c.fill();
 }
 function verlauf(c,x,y,u,v,...farben){
   const g=c.createLinearGradient(x,y,u,v);
   farben.forEach((f,i)=>g.addColorStop(i/(farben.length-1),f));
   return g;
 }
 function maserung(c,links,oben,w,hoehe){
   let seed=37;
   const zufall=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
   for(let j=0;j<hoehe*2.7;j++){
     const a=links+zufall()*(w-links)-w*.42,b=oben+zufall()*hoehe;
     const laenge=(.04+zufall()*.85)*w;
     c.lineWidth=.3+zufall()*1.3;
     c.strokeStyle=zufall()<.58?'#160a0838':'#fdc28b18';
     c.beginPath();c.moveTo(a,b);c.bezierCurveTo(a+laenge*.46,b+zufall()*3,a+laenge*.7,b-3,a+laenge,b+zufall()*2);c.stroke();
   }
 }
 // Statisches Holz und Beschläge nur bei einer Grössenänderung zeichnen.
 function hals(w,h){
   const el=document.createElement('canvas'),{c}=format(el,w,h);
   const links=grenze(w*.118,42,62),oben=3,hoehe=h-grenze(h*.16,19,25);
   const ab=hoehe/6,y=n=>oben+ab*(n-.5),radius=grenze(ab*.438,6.6,14.6);
   const maxBund=Math.max(w<435?4:w<600?5:6,...felder.map(h=>Math.max(0,...(h?.griff||[]).map(g=>g[1]))));
   // Bundabstände der gleichstufigen Stimmung. Jede Oktave halbiert die Mensur.
   const x=b=>links+(w-links-4)*(1-2**(-b/12))/(1-2**(-maxBund/12));
   const mitte=b=>(x(b-1)+x(b))/2;
   const unten=oben+hoehe;
   c.save();c.beginPath();c.roundRect(0,oben,w,hoehe,10);c.clip();
   c.fillStyle='#0b1514';c.fillRect(0,0,w,h);
   c.fillStyle=verlauf(c,0,oben,0,unten,'#31180f','#582f1b','#40231b','#2e1916','#4e2917','#2f1710');
   c.fillRect(links,oben,w,hoehe);
   maserung(c,links,oben,w,hoehe);
   c.fillStyle=verlauf(c,links,0,w,0,'#08040363','#faaf7120','#37150e11','#0006');
   c.fillRect(links,oben,w,hoehe);
   for(const b of [3,5,7,9,12,15,17,19,21]){
     if(b>maxBund)break;
     const r=ab*.256;
     for(const v of (b===12?[2.5,4.5]:[3.5])){
       punkt(c,mitte(b),y(v),r+1,'#1d0e0a');
       punkt(c,mitte(b),y(v),r,verlauf(c,mitte(b)-r,y(v)-r,mitte(b)+r,y(v)+r,'#91a596','#e9e3cd','#b8d2c9','#ecdec9'));
     }
   }
   for(const v of [oben,unten-2.5]){
     c.fillStyle=verlauf(c,0,v,0,v+2.5,'#705344','#f1cf9e','#644639');c.fillRect(links,v,w,2.5);
   }
   for(let b=0;b<=maxBund;b++){
     const a=b?grenze(w/110,3.2,6.8):kapo?10:7,l=x(b)-a/2;
     c.fillStyle='#0801018c';c.fillRect(l+a-1,oben,3,hoehe);
     c.fillStyle=b?verlauf(c,l,0,l+a,0,'#786456','#eadbc7','#fff8e6','#a39587','#675a4c'):
       kapo?verlauf(c,l,0,l+a,0,'#52301e','#efb44f','#ffd990','#b56023','#301e18'):
       verlauf(c,l,0,l+a,0,'#937869','#fff3ce','#e1d3b8','#97816c');
     c.fillRect(l,oben,a,hoehe);
   }
   for(let n=1;n<=6;n++){
     const a=grenze(ab/21,.75,1.25)*(.84+.34*n),v=y(n)-a/2;
     c.fillStyle='#0d0504b5';c.fillRect(links-4,v+1.4,w,a+1);
     c.fillStyle=n>3?verlauf(c,0,v,0,v+a,'#9d6938','#ffe2a9','#cb8e54','#8b5b31'):
       verlauf(c,0,v,0,v+a,'#e7e4d8','#fffbeb','#7b7064');
     c.fillRect(links-4,v,w,a);
     if(n>3){
       c.fillStyle='#38170755';
       for(let j=links+2;j<w;j+=2.5)c.fillRect(j,v,.7,a);
     }
   }
   c.restore();
   const f=grenze(h/11,10.5,14),v=(unten+h)/2;
   text(c,links*.44,v,'Bund',f,'#dfded0');
   for(let b=1;b<=maxBund;b++)text(c,mitte(b),v,b,f,'#dfded0');
   return {el,x,y,ab,links,radius};
 }
 // Bei Korpusschlägen sieht man die Anschlagseite wie im Unterricht.
 function korpus(w,h){
   const el=document.createElement('canvas'),{c}=format(el,w,h);
   const stege=w*.253,m=w*.61,r=Math.min(w*.142,h*.278),v=h*.47;
   const loch=(radius,farbe)=>punkt(c,m,v,radius*r,farbe);
   c.save();c.beginPath();c.roundRect(0,0,w,h,12);c.clip();
   const lack=c.createRadialGradient(m,v,r,m,v,w*.7);
   lack.addColorStop(0,'#ebb874');lack.addColorStop(.62,'#ce8341');lack.addColorStop(1,'#652f12');
   c.fillStyle=lack;c.fillRect(0,0,w,h);maserung(c,0,0,w,h);
   c.fillStyle='#572316';c.beginPath();
   c.moveTo(m+r*1.42,v);
   c.bezierCurveTo(m+r*2.6,h*.65,m+r*1.7,h*.98,m,h*.97);
   c.bezierCurveTo(m-r*.8,h*.95,m-r*1.4,h*.73,m-r*1.14,v);
   c.closePath();c.fill();
   for(const [a,b] of [[1.24,'#38241a'],[1.2,'#f5d193'],[1.16,'#523c2e'],[1.09,'#ffdb8a'],[1.04,'#341a0f'],[1,'#19110e']])loch(a,b);
   c.fillStyle='#2d1712';c.fillRect(m+r*.85,v-r*.46,w,r*.92);
   c.fillStyle='#ebce98';c.fillRect(m+r*1.55,v-r*.46,2,r*.92);
   const a=stege-r*.48,b=v-r*1.1;
   c.shadowColor='#491e11';c.shadowBlur=4;c.shadowOffsetY=2;
   c.fillStyle=verlauf(c,a,0,stege,0,'#472a1e','#291714','#4b2e1c');
   c.beginPath();c.roundRect(a,b,r*.69,r*2.2,5);c.fill();
   c.shadowBlur=c.shadowOffsetY=0;
   c.fillStyle='#e7ce99';c.fillRect(stege-2,v-r*.55,4,r*1.1);
   for(let n=0;n<6;n++){
     const y=v+(n-2.5)*r*.145,x=stege-r*.266;
     c.fillStyle='#0006';c.fillRect(x,y+1,w,1);
     c.fillStyle=n<3?'#e9cc8f':'#fff0d2';c.fillRect(x,y,w,1.5-.137*n);
     punkt(c,x,y,2.35,'#120c07');punkt(c,x,y,1.2,'#f4e6c7');
   }
   c.restore();
   const ziele={K:[stege-r*.48-w*.09,v],T:[w*.394,h*.79],N:[m+r*.65,h*.847],S:[m,v]};
   return {el,ziele};
 }
 function schlagbild(h){
   const {c,w,h:hoehe,el,ziele}=brett;
   c.clearRect(0,0,w,hoehe);c.drawImage(el,0,0,w,hoehe);
   const r=grenze(hoehe*.108,10,19);
   const ziel=s=>s==='g'?'T':s;
   for(const [k,[x,y]] of Object.entries(ziele)){
     if(plan ? !felder.some(f=>ziel(f?.schlag)===k) : k==='S')continue;
     const an=ziel(h?.schlag)===k;
     if(an)punkt(c,x,y,r+4,'#ffecb1bb');
     punkt(c,x,y,r+1.3,an?'#3a230c':'#ffecc592');
     punkt(c,x,y,r,an?gold:'#211a14');
     text(c,x,y,an&&h.schlag==='g'?'t':k,grenze(r*1.16,12,19),an?tinte:'#fffbf4',820);
   }
   dom.bild.setAttribute('aria-label','Gitarrenkorpus. '+(anschlag(h)||'Saiten dämpfen'));
 }
 function groesse(){
   const {bild,tab}=dom;
   if(!bild.clientWidth||!tab.clientHeight||!bild.clientHeight||!tab.clientWidth)return;
   brett={...format(bild),...(beat?korpus:hals)(bild.clientWidth,bild.clientHeight)};
   tabs=format(tab);marke=feldNr=null;zeit(t);
 }
 function form(g){
   return sonder[g]||FokusPlan.tab[g]||'xxxxxx';
 }
 function anschlag(h){
   if(!h)return '';
   if(h.schlag){
     const [art,wo]=schlaege[h.schlag]||['Tap','Holz'];
     return art+' · '+wo;
   }
   const [n,b]=h.griff[0],art=finger[h.finger]||(h.auf?'↑ Aufschlag':'↓ Abschlag');
   return art+' · '+(h.griff.length>1?'Saiten '+n+'–'+h.griff.at(-1)[0]:
      'Saite '+n+' · '+(b?b+'. Bund':'leer'));
 }
 function zeichneGriff(g,h,treffer){
   const {c,w,h:hoehe,el,x,y,ab,links,radius:r}=brett;
   const muster=form(g),finger=FokusPlan.fingerbild(g==='A2'?'Em':g,emZeige)||'000000';
   const ziffer=grenze(ab*.68,10,16);
   c.clearRect(0,0,w,hoehe);c.drawImage(el,0,0,w,hoehe);
   const lage=[];
   for(let n=1;n<=6;n++){
     const art=muster[6-n],ton=h?.griff?.find(([nr])=>nr===n);
     const frei=art==='x'&&!ton;
     const b=ton?ton[1]:Number(art);
     const f=b===Number(art)?Number(finger[6-n]):0;
     const an=treffer.has(n),farbe=an?gold:gruen;
     const v=y(n);
     const a=b?x(b)-Math.min((x(b)-x(b-1))*.38,r+7):links*.636;
     if(an){
       c.save();c.shadowColor='#ffad3c';c.shadowBlur=ab*.48;
       c.fillStyle='#ffaf35ba';c.fillRect(a,v-ab*.125,w-a,ab*.25);
       c.fillStyle='#ffe68b';c.fillRect(a,v-1,w-a,2);c.restore();
     }
     text(c,links*.25,v,namen[n],ziffer,an?gold:frei?'#aebbb4':'#fff9ee');
     if(frei){
       text(c,a,v,'×',ziffer+2,'#fc9f7e');continue;
     }
     if(!b){
       punkt(c,a,v,r*.56,an?gold:'#c7ded2');
       punkt(c,a,v,r*.56-1.6,an?'#fff4c4':'#0c1717');
       lage.push(namen[n]+' leer');continue;
     }
     // Bei einem kleinen Barré liegt derselbe Finger auf benachbarten Saiten.
     if(n>1&&f&&f===Number(finger[7-n])&&b===Number(muster[7-n])){
       c.fillStyle=gruen;c.fillRect(a-r*.64,v-ab+r*.65,r*1.28,ab-1.3*r);
     }
     punkt(c,a,v,r+1.1,'#071413');punkt(c,a,v,r,farbe);
     text(c,a,v,f||'•',ziffer,tinte,840);
     lage.push(namen[n]+', Bund '+b+(f?', Finger '+f:''));
   }
   dom.bild.setAttribute('aria-label',lage.length?'Griffbrett. '+lage.join('. '):'Alle sechs Saiten gedämpft');
 }
 function saiten(c,w,h,links,oben,zahl){
   const ab=(h-oben-2)/zahl,y=n=>oben+(n-.5)*ab;
   for(let n=1;n<=zahl;n++){
     c.fillStyle='#b3b8a9';c.fillRect(links,Math.round(y(n)),w-links-8,1);
     text(c,links*.5,y(n),zahl===6?namen[n]:['Hoch','Saite','Tief'][n-1],grenze(ab*.86,10,12),'#405448');
   }
   return {ab,y};
 }
 function legende(c,w,h,g){
   const muster=form(g);
   const {ab,y}=saiten(c,w*.29,h,23,3,6);
   for(let n=1;n<=6;n++){
     c.fillStyle='#faf6e9';c.fillRect(w*.16-7,y(n)-ab/2,14,ab);
     text(c,w*.16,y(n),muster[6-n]==='x'?'×':muster[6-n],grenze(ab,11,16),tinte);
   }
   c.textAlign='left';
   const f=grenze(w*.041,11,15);
   text(c,w*.32,h*.22,'Griffbrett · Finger 1–4',f,tinte,810);
   text(c,w*.32,h*.5,'Tabulatur · Bundnummer',f,tinte);
   text(c,w*.32,h*.78,'0 = leer    × = stumm',f,'#49635b');
   c.textAlign='center';
   dom.tab.setAttribute('aria-label','Tabulatur von der tiefen E-Saite zur hohen e-Saite. '+muster.split('').join(', '));
 }
 function tabulatur(g,spalte){
   const {c,w,h}=tabs;
   c.fillStyle='#faf6e9';c.fillRect(0,0,w,h);
   if(!plan&&!beat){legende(c,w,h,g);return}
   const anz=laenge>8&&w>=640?16:8;
   const von=Math.floor(grenze(spalte,0,laenge-1)/anz)*anz,bis=Math.min(von+anz,laenge);
   const links=beat?46:26,oben=grenze(h*.17,16,24);
   const {ab,y}=saiten(c,w,h,links,oben,beat?3:6);
   const dx=(w-links-10)/(bis-von),x=j=>links+(j-von+.5)*dx;
   const f=grenze(ab*.97,10,16);
   const takt=plan?.von||0;
   text(c,links*.5,oben/2,beat?'Puls':'TAB',10,'#556555');
   const belegt=[];
   for(let j=von;j<bis;j++){
     const a=x(j),treffer=j===spalte,hit=felder[j],i=(j+takt)%8;
     if(i===0&&j>von){c.fillStyle='#486355';c.fillRect(a-dx/2,3,1.5,h-7)}
     if(treffer){
       const breite=Math.min(38,dx*.93);
       c.fillStyle='#ffda8ace';c.beginPath();c.roundRect(a-breite/2,1,breite,h-2,6);c.fill();
     }
     if(j===plan?.marke){c.fillStyle='#b34f25';c.fillRect(a-8,0,16,2)}
     const zaehler=einzeln?(beat?'Schlag':felder[j]?.griff?.length>1?'Akkord':'Einzelton'):i%2?'&':1+i/2;
     text(c,a,oben*.5,zaehler,grenze(oben*.78,10,14),i%2?'#62766b':tinte);
     if(!hit)continue;
     if(hit.schlag){
       const [art,,reihe]=schlaege[hit.schlag]||['Tap','',0];
       const v=y(beat?reihe+1:3.5);
       c.fillStyle=treffer?tinte:'#e1e6d9';
       c.beginPath();c.roundRect(a-11,v-10,22,20,6);c.fill();
       text(c,a,v,hit.schlag==='g'?'t':hit.schlag,14,treffer?gold:tinte,840);
       belegt.push(art);
     }else{
       for(const [n,b] of hit.griff){
         const breit=grenze(f*(b>9?1.35:1.1),13,dx*.89);
         c.fillStyle=treffer?'#ffdb8d':'#faf6e9';
         c.fillRect(a-breit/2,y(n)-ab*.47,breit,ab*.94);
         text(c,a,y(n),b,f,j<spalte?'#66776c':tinte,treffer?840:710);
       }
       belegt.push(hit.griff.map(([n,b])=>namen[n]+b).join(' '));
     }
   }
   dom.strich.style.left=links+'px';
   tabs.von=von;tabs.bis=bis;
   dom.tab.setAttribute('aria-label',(beat?'Schläge':'Tabulatur')+'. '+belegt.join(', '));
 }
 function zeit(sekunden){
   t=sekunden;
   if(!brett||!tabs)return;
   const vorschau=!Number.isFinite(t);
   const zeitpunkt=vorschau?(einzeln ? .35 : -1):t;
   const pos=zeitpunkt/step;
   const j=einzeln?0:Math.floor(pos+.0000001);
   const v=grenze(j,0,laenge-1);
   const h=felder[j];
   const g=beat?'M':felder[v]?.chord||plan?.bars?.[Math.floor(v/8)]||griff;
   const an=new Set();
   if(h?.griff){
     // Dieselbe Reihenfolge und derselbe Versatz wie bei Sound.vorspiel.
     const tempo=grenze(h.tempo||1,.25,2);
     const reihe=typeof h.auf==='boolean'?[...h.griff].sort(([a],[b])=>h.auf?a-b:b-a):h.griff;
     reihe.forEach(([n],i)=>{
       if(zeitpunkt+1e-6>=h.zeit+.015*i/tempo&&zeitpunkt<(h.enden?.[n]??h.bis??Infinity))an.add(n);
     });
   }
   const zustand=j+'-'+g+'-'+[...an].join('');
   if(marke!==zustand){
     marke=zustand;
     dom.griff.textContent=kurz[g]||g;
     const vorher=felder[v-1];
     const ruhe=beat?'Saiten locker dämpfen':plan?'Punkte = Finger · TAB = Bund':'Finger auf die Punkte';
     dom.info.textContent=anschlag(h)||(plan&&zeitpunkt<0&&!vorschau?'Gleich geht’s los':
       vorher?.chord===g&&j===v?anschlag(vorher):ruhe);
     if(beat)schlagbild(h);
     else zeichneGriff(g,h,an);
   }
   if(j!==feldNr){
     feldNr=j;tabulatur(g,j);
   }
   if(plan&&!einzeln){
     const anteil=grenze((pos-tabs.von)/(tabs.bis-tabs.von),0,1);
     dom.strich.style.transform='scaleX('+anteil+')';
   }
 }
 function zeigen(d={}){
   const box=document.getElementById('fSaiten');
   if(!box)return;
   if(!dom||dom.box!==box)dom=aufbau(box);
   plan=d.plan;griff=d.griff||plan?.bars?.[0]||'frei';
   kapo=Number(d.kapo)||0;emZeige=!!d.emZeige;
   dom.kapo.textContent=kapo?'Kapo '+kapo:'';
   step=plan?.step>0?plan.step:.5;
   const hits=plan?.hits||[];
   einzeln=!!plan?.einzeln;
   beat=hits.length?hits.every(h=>!!h.schlag):griff==='M';
   dom.strich.hidden=!plan||einzeln;
   laenge=einzeln?1:Math.max(1,plan?.pat?.length||0,Math.round((plan?.dauer||0)/step));
   felder=Array(laenge).fill(null);
   for(const hit of hits){
     const zeit=hit.zeit||0;
     const n=einzeln?0:Math.round(zeit/step);
     if(n>=0&&n<laenge)felder[n]={...hit,zeit};
   }
   brett=tabs=null;t=undefined;groesse();
 }
 return {zeigen,zeit};
})();
