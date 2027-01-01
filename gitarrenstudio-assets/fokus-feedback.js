// Timing der zwei Takte. Alle Zeiten beziehen sich auf die erste Eins.
// Die Messung verrät weder die benutzten Finger noch die Anschlagstärke.
window.FokusFeedback=(()=>{
 'use strict';
 const ort=i=>'Takt '+(i<8?1:2)+' · Schlag '+(1+Math.floor(i%8/2))+(i%2?' und':'');
 function mittel(a){return a.reduce((s,v)=>s+v,0)/a.length}
 function auswerten(plan,zeiten,streng=false){
   const step=1000*plan.step,feld=t=>Math.max(0,Math.min(15,Math.round(t/step)));
   const soll=plan.hits.map(h=>({t:1000*h.zeit,i:feld(1000*h.zeit)})).sort((a,b)=>a.t-b.t);
   const ist=Array.from(zeiten).filter(Number.isFinite).map(t=>1000*t).sort((a,b)=>a-b);
   const anzahl=ist.length,ziel=streng?Math.min(35,.14*step):Math.min(60,.22*step);
   let treffer=0,streuung=null;
   const bericht=(art,fehlerIndex,kurz,rat)=>({ok:art==='gut',art,anzahl,treffer,fehlerIndex,kurz,rat,streuung});
   if(!anzahl)return bericht('stille',null,'Kein klarer Einsatz',
     'Spiel den ersten Einsatz näher am Mikrofon. Nimm für den Klick Kopfhörer.');
   // Ein gleichmässig verzögertes Signal kann bei schnellen Achteln näher
   // am Folgeschlag liegen. Nur eine vollständige, stabile Folge so zuordnen.
   const reihe=soll.map((h,k)=>ist[k]-h.t);
   const konstant=a=>a.length>=2&&Math.max(...a)-Math.min(...a)<=ziel*.75;
   const kontrolliert=anzahl===soll.length&&reihe.every(d=>Math.abs(d)<=Math.min(210,step*.8))&&
     (konstant(reihe)||[true,false].every(eins=>konstant(reihe.filter((d,k)=>(soll[k].i<8)===eins))));
   // Sonst gehört jeder Messpunkt höchstens einem Achtelfeld. Von mehreren
   // Anschlägen im Feld zählt nur der nächste, alle übrigen bleiben sichtbar.
   const frei=new Set(ist.keys()),paare=[],fehlt=[];
   for(const [k,h] of soll.entries()){
     let j=kontrolliert?k:null,abstand=step/2-1e-6;
     if(!kontrolliert)for(const p of frei){
       const d=Math.abs(ist[p]-h.t);
       if(d<abstand){j=p;abstand=d}
     }
     if(j===null){fehlt.push(h);continue}
     frei.delete(j);
     const d=ist[j]-h.t;
     if(Math.abs(d)<=ziel+1e-6)treffer++;
     paare.push({i:h.i,d});
   }
   const werte=paare.map(p=>p.d),mitte=werte.length?mittel(werte):0;
   if(werte.length>=2)streuung=Math.round(Math.sqrt(mittel(werte.map(d=>(d-mitte)**2))));
   if(fehlt.length){
     const h=fehlt[0],i=h.i;
     const dazwischen=[...frei].some(j=>Math.abs(Math.abs(ist[j]-h.t)-step/2)<Math.min(.05*step,14));
     if(dazwischen)return bericht('timing',i,ort(i)+' · zwischen zwei Achteln',
       'Ich kann den Einsatz nicht sicher zuordnen. Zähle die Achtel laut und spiele nur diese Stelle.');
     return bericht('fehlt',i,ort(i)+' · '+(fehlt.length===1?'Anschlag fehlt':fehlt.length+' Anschläge fehlen')+(frei.size?' · '+frei.size+' extra':''),
       i%2?'Sprich die Zahl und das «und» gleich lang. Spiele erst auf «und».':
         'Zähle den Takt mit allen «und» durch. Spiele zuerst nur die markierte Zählzeit.');
   }
   if(frei.size){
     const i=feld(ist[frei.values().next().value]);
     return bericht('extra',i,ort(i)+' · '+(frei.size===1?'Zusatzschlag':frei.size+' zusätzliche Schläge'),
       plan.pat[i]==='.'?'Lass diese Pause frei. Zähle das Achtel trotzdem laut mit.':
         'Ich höre hier einen zusätzlichen Einsatz. Spiele diese Zählzeit einmal und lass den Ton ausklingen.');
   }
   if(kontrolliert&&konstant(werte)&&treffer<anzahl&&Math.abs(mitte)>ziel){
     return bericht('versatz',null,'Beide Takte · '+Math.round(Math.abs(mitte))+' ms '+(mitte>0?'spät':'früh'),
       'Der Versatz ist gleichmässig. Prüfe die Gerätelatenz mit Kabelkopfhörern, bevor du das Tempo änderst.');
   }
   const a=paare.filter(p=>p.i<8),b=paare.filter(p=>p.i>=8);
   if(b.length>=2&&(a.length>=2||a.length===1&&Math.abs(a[0].d)<=ziel*.5)){
     const davor=mittel(a.map(p=>p.d)),danach=mittel(b.map(p=>p.d)),wechsel=danach-davor;
     if(Math.abs(wechsel)>ziel&&Math.abs(danach)>Math.abs(davor)&&
        b.every(p=>(p.d-davor)*Math.sign(wechsel)>ziel*.5)){
       const frueh=wechsel<0,i=b[0].i;
       return bericht('timing',i,ort(i)+' · Ø '+Math.round(Math.abs(wechsel))+' ms '+(frueh?'früher':'später')+' als Takt 1',
         frueh?'Zähle «vier und eins» ohne Eile. Lass das letzte Achtel vor dem Taktwechsel ganz stehen.':
           'Halte die Viertel mit dem Fuss. Zähle «vier und eins» ohne Lücke über den Taktwechsel.');
     }
   }
   if(treffer<anzahl||streuung>ziel*.65){
     const {i,d}=paare.reduce((x,y)=>Math.abs(x.d)>=Math.abs(y.d)?x:y);
     return bericht('timing',i,ort(i)+' · '+Math.round(Math.abs(d))+' ms '+(d<0?'früh':'spät'),
       d<0?'Zähle die Achtel laut. Warte bis zur markierten Silbe und spiele genau mit ihr.':
         'Übe das Achtel davor und den markierten Einsatz als Paar. Halte den Abstand gleich.');
   }
   return bericht('gut',null,treffer+'/'+soll.length+' im Puls'+(streuung===null?'':' · '+streuung+' ms Streuung'),
     'Wiederhole beide Takte mit weniger Klicks und halte die Viertel mit dem Fuss.');
 }
 return Object.freeze({auswerten});
})();
