/* Die Hände folgen der Wiedergabeuhr, unabhängig von der Bildrate. */
window.Handbild=(()=>{
  'use strict';
  const $=id=>document.getElementById(id);
  const canvas=$('nah'),photo=$('photo'),perspective=$('view');
  const anzeige=window.Saitenanzeige?.(canvas);
  let speech=null,scene=null, view='bild', raf=0, line=null, current='', still=null, forced=false;
  let detail=null, manual=false, idle=0, sichtbar=true;
  // Leerlauf: auch ohne Ton atmet, blinzelt und wiegt sich der Lehrer leicht
  // (rund 20 Bilder je Sekunde, nur sichtbar, nie bei «weniger Bewegung»).
  const idleTime=()=>window.Sound?.bewegungszeit?.()??performance.now()/1000;
  // Ein erkannter Anschlag löst nur eine kleine Geste im laufenden Bild aus.
  // Schnelle Folgen dürfen keine neue Render-Schleife oder hektisches Nicken auslösen.
  let reactionAt=-Infinity, direction=0, peaked=false;
  function react(delta,kind){
    if(!line||reduce.matches||!Number.isFinite(delta))return;
    const now=idleTime();
    if(now-reactionAt<.6)return;
    reactionAt=now;peaked=false;direction=kind==='ok'?1:-1;
  }
  // Rückmeldungen erst nach einer ausgewerteten Runde. Die Stimme darf
  // früher ausklingen als die Geste. Ein neuer Versuch bricht beides ab.
  let antwort=null,versuche=0,perfekt=0,letzterJubel=-Infinity;
  function rueckblick({treffer,gesamt,extra,klang}){
    antwort=null;
    if(line||detail||view!=='lehrer'||reduce.matches||!gesamt)return;
    const zeit=idleTime();
    const sauber=!(klang&&Object.values(klang).some(k=>k.ist!==k.soll));
    const gut=sauber&&treffer>0&&treffer/(gesamt+extra)>=.8;
    const ganz=gut&&treffer===gesamt&&!extra&&gesamt>=4;
    // Erster vollständig gespielter Takt, danach nur gelegentlich.
    const gross=ganz&&++perfekt%3===1&&zeit-letzterJubel>15;
    if(gross)letzterJubel=zeit;
    antwort={zeit,gross,gut,stark:ganz,art:versuche++%3};
    paint();
  }
  function ausdruckNachVersuch(now){
    if(!antwort)return null;
    const {zeit,gross,gut,stark,art}=antwort;
    const t=now-zeit;
    if(t<0||t>(gross?3.2:2.15)||line||detail||reduce.matches||view!=='lehrer'){
      antwort=null;return null;
    }
    const bogen=(mitte,dauer)=>Math.exp(-(((t-mitte)/dauer)**2));
    const jubel=gross?ease(t/1.1)*ease((3.2-t)/1.1):0;
    const anfeuern=gross?ease((t-1.04)/.34)*ease((2.18-t)/.41):0;
    const staerke=ease(t/.32)*ease(((gross?3.15:2.08)-t)/.74);
    const lachen=gut?staerke*(stark?.94:.68):0;
    const nick=gut?bogen(.49+.055*art,.16)-.25*bogen(.24,.11)
      +(art===1?.54*bogen(.92,.16):0):.3*bogen(.86,.25);
    return {jubel,anfeuern,lachen,nick,ermutigen:gut?0:staerke,seite:[1,-1,.45][art],
      heben:bogen(.29,.17)+.43*anfeuern};
  }
  function halt(){cancelAnimationFrame(raf);raf=0;clearTimeout(idle);idle=0}
  const reduce=matchMedia('(prefers-reduced-motion: reduce)');
  function refresh(){
    photo.classList.add('hand');
    canvas.hidden=view==='bild';
    if(canvas.hidden){anzeige?.verbergen?.();anzeige?.aus();anzeige?.kamera?.(false);}
    $('camBtns').hidden=canvas.hidden;
    $('nowPlaying').hidden=false;
    $('ladeBuehne').hidden=!canvas.hidden;
    perspective.hidden=!canvas.hidden;
    for (const btn of document.querySelectorAll('[data-cam]')) btn.setAttribute('aria-pressed',String(btn.dataset.cam===view));
  }
  function disable(){
    halt();
    if(scene){try{scene.dispose()}catch(_){}scene=null}
    view='bild';refresh();forced=true;
    $('magnify').disabled=true;
    if(detail)detail.failed();
    $('ladeBuehne').textContent='3D ist gerade nicht verfügbar. Ton und Tabs funktionieren weiter.';
    $('status').textContent='3D fehlt · Ton & Tabs aktiv';
  }
  function show(next,byUser=false,defer=false){
    if(byUser&&!detail){forced=next==='bild';manual=true}
    if(!window.Links||!window.Nah||!window.Rechts){
      if(document.readyState!=='loading')disable();
      if(byUser)$('status').textContent='3D lädt noch …';
      return;
    }
    view=next==='bild'?'lehrer':next;
    refresh();
    try{
      if(!scene)scene=Nah.create(canvas);
      $('magnify').disabled=false;
      if(!defer)paint();
    }catch(e){disable()}
  }
  if('IntersectionObserver' in window)new IntersectionObserver(e=>{sichtbar=e[e.length-1].isIntersecting;if(sichtbar&&!raf&&!idle)paint()}).observe(canvas);
  document.addEventListener('visibilitychange',()=>{if(document.visibilityState==='visible'&&!raf&&!idle)paint()});
  const chord=s=>s==='E'||s==='D'||s==='A';
  function griffzeit(grip,change){
    // Erst die letzte Saite des Abschlags ausspielen. Den Folgegriff
    // vor dem nächsten Ton schliessen, beim Snap bereits vor dem Zug.
    const gap=change.t-grip.t;
    if(chord(grip.arm)&&chord(change.arm)&&Sound.griffzeit)return Sound.griffzeit(grip.c,change.c,gap);
    const frei=gap-(grip.c==='A'?.060:chord(grip.c)?.045:0)-.005;
    // Schnelle Sololäufe brauchen den Weg zwischen den Tönen, gerade
    // für den kleinen Finger auf dem fünften Bund.
    const lauf=/^[ph]/.test(grip.arm)&&/^[ph]/.test(change.arm);
    const wechsel=lauf&&(change.arm==='p5'||grip.arm==='p5');
    // Die Kuppe sitzt vor dem Zupfen. In dichten Folgen den Weg früh
    // beginnen, in Pausen den klingenden Griff länger stehen lassen.
    const vorlauf=Math.min(change.c==='X'?.10:lauf?.006:.014,Math.max(0,frei)*.27);
    const dauer=lauf?Math.min(wechsel?.34:.275,gap*(wechsel?.94:.90)):Math.min(.29,gap*.79);
    return {duration:Math.max(.001,Math.min(dauer,frei-vorlauf)),vorlauf};
  }
  // Der eigentliche Weg beginnt oft erst kurz vor dem zweiten Anschlag.
  function griffmitte(muster,dt,haltung){
    const folge=data(muster,dt,1,null,0,haltung),a=folge.at(-2),b=folge.at(-1);
    if(!a||!b)return 0;
    if(!a.arm||!b.arm||a.arm===b.arm)return (a.t+b.t)/2;
    const {duration,vorlauf}=griffzeit(a,b);
    return b.t-vorlauf-duration/2;
  }
  function locate(time,items){
    let before=null,after=null,grip=null,change=null,index=0;
    for(const hit of items){
      if(hit.t<=time){
        index++;before=hit;if(hit.arm)grip=hit;
      }else{
        if(!after)after=hit;
        if(hit.arm){change=hit;break}
      }
    }
    const from=grip?grip.arm:change?change.arm:'R';
    const to=change?change.arm:from;
    let mix=1;
    if(from!==to){
      const wechselzeit=griffzeit(grip,change);
      mix=Math.min(1,Math.max(0,1-(change.t-time-wechselzeit.vorlauf)/wechselzeit.duration));
    }
    // Vor einem Griffwechsel hinschauen und über folgende Holzschläge
    // hinweg beim Griff bleiben. Überlappende Blicke bilden eine Phrase.
    let fokus=0;
    for(let i=index-1;i>=0&&time-items[i].t<1.15;i--){
      if(items[i].blick)fokus=Math.max(fokus,items[i].blick*ease((items[i].t+1.15-time)/.65));
    }
    for(let i=index;i<items.length&&items[i].t-time<.54;i++){
      if(items[i].blick)fokus=Math.max(fokus,items[i].blick*ease((time+.54-items[i].t)/.31));
    }
    return {index,fokus,before:before&&before.c,after:after&&after.c,since:before?time-before.t:10,
      until:after?after.t-time:10,from,to,mix};
  }
  // Vom aktuellen Zeitpunkt aus rückwärts lesen. Dadurch bleibt das
  // Ausschwingen auch beim Zurückspulen und bei einem Kamerawechsel gleich.
  function saiten(items,hit,detail){
    if(!hit.index)return null;
    const jetzt=hit.since+items[hit.index-1].t,noten=[];
    let ab=null;
    for(let j=hit.index-1;j>=0;j--){
      const {c,t,kraft}=items[j],seit=Math.max(0,jetzt-t);
      if(seit>.66||c==='K')break;
      if(c==='S'||c==='X'){
        if(!ab)noten.push({nr:6,bund:0,alter:seit,stumm:true,slap:c==='S'});
        break;
      }
      const solo=c[0]==='p'||c[0]==='h';
      if(!solo&&!chord(c))continue;
      const tab=solo?null:Sound.tab?.[c]?.trimEnd();
      const start=solo?(c[0]==='p'?1:2):tab?.length;
      if(!start)break;
      // Auf einer anderen Saite klingt der letzte Ton wie in Sound.play
      // 64 ms nach. Auf derselben Saite ersetzt der Anschlag die Schwingung.
      if(ab&&(!solo||!ab.solo||ab.nr===start||ab.seit>=.064))break;
      const pegel=ab?Math.max(0,1-ab.seit/.064):1;
      for(let nr=start;nr>=(solo?start:1);nr--){
        if(detail?.einzeln&&detail.einzeln!==nr)continue;
        // Dieselbe Kuppe dämpft die sichtbare Saite und ihren Ton.
        if(!solo&&chord(hit.after)&&Sound.loesezeit&&hit.index>0){
          const ende=Sound.loesezeit(c,hit.after,nr,hit.since+hit.until,hit.before);
          if(-hit.until>=ende)continue;
        }
        const alter=detail?.tonZeit??(seit-(start-nr)*.015);
        if(alter>=-1e-7)noten.push({nr,bund:Number(solo?c[1]:tab[nr-1]),alter:Math.max(0,alter),
          solo,kraft:(kraft||1)*pegel});
      }
      if(!solo||ab||seit>=.064)break;
      ab={seit,solo,nr:start};
    }
    return noten.length?noten:null;
  }
  function data(pattern,dt,reps,steps,offset=0,haltung){
    const items=[];
    const len=pattern.length;
    // Bei reinen Korpusgrooves mit Kick alle Saiten locker dämpfen.
    // Ein Akkord gilt auch auf dazwischenliegenden Holzschlägen weiter.
    let arm=haltung??(/[KSX]/.test(pattern)&&!/[EAD0-6]/.test(pattern)?'M':'');
    for(let r=(reps===Infinity?-1:0);r<(reps===Infinity?2:reps);r++){
      for(let i=0;i<len;i++){
        const c=pattern[i];
        if(c==='.')continue;
        const note=SAITE[c];
        const blick=note?(note.fret===5?1:.73):chord(c)?(arm===c?.47:1):0;
        if(note||chord(c))arm=note?.pose||c;
        else if(c==='S'||c==='X')arm='M';
        // Den Griff auch beim letzten Tap vor dem Wechsel noch halten.
        const kraft=steps?Sound.gewicht?.(c,offset+r*len+i,steps):1;
        items.push({t:dt*(r*len+i),c:note?.pose||c,arm,blick,kraft});
      }
    }
    return items;
  }
  // Exakt die gewählte Zählzeit auswerten. Derselbe Tap kann z. B. im
  // ersten Takt Em und im zweiten Am halten. Die Lupe zeigt auch den Weg
  // vom vorigen Griff. Am Anfang wird das Aufsetzen einzeln vorgeführt.
  function griffAn(pattern,index){
    const items=data(pattern,1,1);
    const {from:ziel}=locate(index,items);
    const davor=items.filter(e=>e.t<index).pop();
    const halten=/^[KTgN]$/.test(pattern[index]);
    const von=halten?ziel:davor?(davor.arm||ziel):soloRest(pattern[index]);
    if(!SAITE[pattern[index]])return {von,ziel};
    // In der Solo-Lupe bestimmt die wirkliche Notenfolge die Bereitschaft
    // beider Hände. Die Nachbartöne selbst werden nicht angespielt.
    const danach=items.find(e=>e.t>index);
    const vorher=/^[ph]/.test(davor?.c)?davor.c:null;
    const weiter=/^[ph]/.test(danach?.c)?danach.c:null;
    return {von,ziel,vorher,weiter,frei:soloRest(pattern[index])};
  }
  function einzelton(griff,t){
    // Aus der Mitte der Zupfbewegung in den Kontakt und zurück. In der
    // Nähe von t=0 läuft die Originalbewegung auf der Uhr des Einzeltons.
    const davor=t<0,rand=davor?griff.vorher:griff.weiter;
    const weg=Math.abs(t);
    if(!rand)return davor?Rechts.pose(null,griff.ziel,10,weg):Rechts.pose(griff.ziel,null,weg,10);
    const abstand=.28;
    const u=Math.min(1,weg/abstand);
    const dt=abstand*u*(1-.5*u);
    return davor?Rechts.pose(rand,griff.ziel,abstand-dt,dt):
      Rechts.pose(griff.ziel,rand,dt,abstand-dt);
  }
  function tapPhase(since,until){
    const gap=since+until;
    if(gap<=.32)return since/gap;
    // Nicht über eine ganze Pause in Zeitlupe abheben. Den Bogen
    // in der Mitte sanft anhalten, die Ankunft wieder beschleunigen.
    const u=Math.min(1,Math.min(since,until)/.16);
    const weg=.5*u*(1+u-u*u);
    return since<until?weg:1-weg;
  }
  // Nach dem Kontakt erst die Kuppe entlasten. Nur der kurze Rückweg
  // wird abgefedert. Der Anlauf und der Zeitpunkt des Folgeanschlags
  // bleiben auf der Audio-Uhr, auch nach einer ausgelassenen Anzeige.
  function rueckfederung(hit){
    const {before,after,since,until}=hit;
    if(!/^[KTgN]$/.test(before)||after&&!/^[KTgN]$/.test(after))return hit;
    const span=Math.min(before==='K'?.062:before==='g'?.036:.045,(since+until)*.28);
    if(since>=span||span<=0)return hit;
    const druck=since*(1-since/span)**2;
    return {...hit,since:since-druck,until:until+druck};
  }
  const ease=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};
  const fenster=(t,a,b,r)=>ease((t-a)/r)*ease((b-t)/r);
  // Impulse der mitgelieferten deutschen Aufnahmen in Sekunden.
  // Die Kontakte verwenden die gleichen Gelenkbahnen wie das Vorspiel.
  const beispiele={
    213:[[4.42,'K']],215:[[3.05,'K']],216:[[8.38,'N']],217:[[7.03,'N']],
    219:[[3.30,'K'],[3.54,'K'],[3.82,'K'],[4.05,'N']]
  };
  function vortrag(id,dauer){
    const clip=window.Unterricht?.clip(id);
    const zeit=Number.isFinite(dauer)?dauer:(clip?.lip?.length||0)*.75/200;
    const schlaege=clip&&window.Reisestimme?.[id]?.lip===clip.lip&&beispiele[id];
    // Die Betonung der Aufnahme gibt die Kopfgesten vor. Nur deutliche,
    // voneinander getrennte Silben bekommen einen eigenen Akzent.
    const akzente=[];
    if(clip?.lip&&window.Lehrerlippen){
      let vorher=0,wert=0;
      for(let i=1;i/20<Math.min(zeit,120);i++){
        const x=Lehrerlippen.pose(clip.lip,i/20,id).accent||0;
        const t=(i-1)/20;
        if(wert>.24&&wert>=vorher&&wert>x&&t>.25&&t<zeit-.28){
          const alt=akzente[akzente.length-1];
          if(!alt||t-alt.t>1.14)akzente.push({t,wert});
          else if(wert>alt.wert+.14)Object.assign(alt,{t,wert});
        }
        vorher=wert;wert=x;
      }
    }
    return {zeit,akzente,beispiel:schlaege?schlaege.map(([t,c])=>({t,c})):null};
  }
  function erklaeren(s,t){
    const {id,zeit,akzente,beispiel}=s;
    let nick=0,lift=0;
    for(const a of akzente){
      const x=t-a.t;
      if(Math.abs(x)>.65)continue;
      const b=a.wert*Math.exp(-((x+.15)**2)/.039);
      lift+=b;nick+=a.wert*Math.exp(-((x-.10)**2)/.032)-.59*b;
    }
    const mitte=akzente.find(a=>a.t>.84&&a.t<zeit-.78)?.t??Math.min(1.2,zeit*.45);
    const invite=[160,161,194,195,202].includes(id)||id>=9000;
    const k=detail?.symbol||({145:'K',147:'N',108:'T',88:'g',138:'X'})[id]||current.replaceAll('.','')[0];
    const ziel=beispiel?.[0].c||k;
    const direct=/^[KTgNSXEAD]$/.test(ziel)?ziel:null;
    const fret=!!SAITE[ziel]||chord(ziel);
    let focus=0,offer=0,curl=0,weight=0,wide=0;
    if(beispiel){
      const an=beispiel[0].t,aus=beispiel[beispiel.length-1].t;
      focus=fenster(t,an-.88,aus+.67,.40);
      wide=fenster(t,Math.max(.1,an-1.85),zeit+.24,.86);
      if(id===219){
        // Nach «Schau» die Vorbereitung der Snare einmal langsam zeigen.
        weight=fenster(t,5.80,8.68,.72);
        focus+=fenster(t,5.42,8.35,.54);
      }else{
        weight=fenster(t,.25,an-.32,.46);
        focus+=.72*fenster(t,.1,an-.32,.48);
        wide=Math.max(wide,fenster(t,0,an,.68));
      }
    }else if(zeit>1.2){
      const zeigen=direct&&!invite&&!fret;
      const laenge=Math.min(zeit-.15,mitte+1.24);
      if(zeigen||fret){
        weight=zeigen?fenster(t,mitte-.46,laenge,.48):0;
        focus=fenster(t,mitte-.65,laenge-.10,.32);
      }else{
        const hand=x=>fenster(x,mitte-.54,laenge,.56);
        offer=hand(t);curl=hand(t)-hand(t-.09);
      }
      wide=fenster(t,Math.max(0,mitte-1.08),Math.min(zeit+.35,laenge+.64),.66);
    }
    return {nick,lift,offer,curl,weight,direct:id===219?'N':direct,focus:Math.min(1,focus),fret,wide};
  }
  // Im Stand und nach einer Ansage federt das Handgelenk aus. Die
  // Animation wechselt nur zwischen Posen, nie zwischen einzelnen Noten.
  let ausgang=null;
  function uebergang(modus,zeit,vorlauf){
    if(!ausgang||ausgang.modus!==modus){
      const alt=ausgang;
      ausgang={modus,zeit,from:alt?.angles,griff:alt?.links};
    }
    // Beim Snap braucht die Kuppe bis zu 143 ms / 0,72 für den Haken.
    // Die Geste aus der Ruhepose muss bis dahin vollständig abgeklungen sein.
    const erster=modus===line&&line.first[0];
    const reserve=erster?.c==='X' ? .20-erster.t : 0;
    const dauer=modus===line?Math.min(.30,Math.max(0,vorlauf+zeit-ausgang.zeit-reserve)):.31;
    return {from:ausgang.from,blend:dauer>0?ease((zeit-ausgang.zeit)/dauer):1};
  }
  // Bei einem gehaltenen Griff bleiben die Knochen relativ zur Gitarre
  // unverändert. Nur das Instrument und der Arm bewegen sich weiter.
  let fest,netz;
  function greife(von,zu,t,abstand=0,locker=0){
    const ziel=von===zu||t>=1?zu:t<=0?von:null;
    if(ziel==='M'&&locker)return Links.pose('M','M',1,0,locker);
    if(!ziel||abstand>0)return Links.pose(von,zu,t,abstand);
    if(ziel!==fest){netz=Links.pose(ziel,ziel,1);fest=ziel}
    return netz;
  }
  // Die Augen lesen die nächste Lage, der Körper formt eine Gruppe von
  // Tönen. Keine Zufallswerte pro Bild, auch bei Pausen und Kameraschnitten.
  function ausdruck(items,hit,speed){
    const j=hit.index;
    const jetzt=j?items[j-1].t+hit.since:items[j].t-hit.until;
    // Auch bei langsam gezählten Vierteln bleiben die Schläge verbunden.
    const viertel=1/Math.max(.5,speed), halten=Math.max(.88,viertel+.31);
    let gruppe=0,impuls=0,anlauf=0,lage=0,gewicht=0,spannung=0;
    for(let i=Math.max(0,j-12);i<Math.min(items.length,j+9);i++){
      const note=items[i], d=jetzt-note.t;
      if(d<-.65||d>halten)continue;
      const vorher=items[i-1], pause=vorher?note.t-vorher.t:10;
      const auftakt=ease((pause-.29)/.44)*ease((pause/viertel-.87)/.74);
      const blick=ease((d+.56)/.39)*ease((.45-d)/.37);
      const ton=/^[ph]/.test(note.c);
      const hart=note.c==='K'||note.c==='S'||note.c==='N'||note.c==='X';
      const ziel=ton?1-.078*Number(note.c[1]):chord(note.c)?.82:note.c==='K'?-.84:hart?-.54:-.39;
      // Die Augen folgen dem nächsten Akzent, nicht jeder leisen Triole.
      const w=blick*(.55+.45*auftakt)*(note.c==='g'?.25:1);
      lage+=w*ziel;
      gewicht+=w;
      const weg=ton&&vorher?.arm?Math.abs(Number(note.c[1])-(Number(vorher.arm[1])||0)):0;
      spannung=Math.max(spannung,blick*Math.min(1,weg/3));
      gruppe=Math.max(gruppe,ease((d+.51)/.39)*ease((halten-d)/.59));
      const ballen=note.c==='K'?.72*ease((d+.34)/.24)*ease((.16-d)/.23):0;
      anlauf=Math.max(anlauf,ballen,auftakt*ease((d+.48)/.31)*ease((.26-d)/.37));
      // Ein kurzer Vorimpuls vor dem Akzent, der Kopf erreicht den tiefsten
      // Punkt etwas nach dem Ton. Schnelle Nebennoten lösen kein Nicken aus.
      const schlag=note.t*speed, betont=Math.abs(schlag-Math.round(schlag))<.001;
      const staerke=note.c==='g'?0:Math.max(.76*auftakt,hart?.86:0,betont?(Math.round(schlag)%4===0?1:.57):.06);
      const punkt=(d-.061)/(d<.061?.118:.202);
      impuls+=staerke*(Math.exp(-punkt*punkt)-.49*Math.exp(-(((d+.123)/.134)**2)));
    }
    const luecke=ease(((hit.since+hit.until)/viertel-.94)/.82);
    const atmen=luecke*ease((hit.since-.07)/.39)*ease((hit.until-.105)/.44);
    return {gruppe,impuls:Math.tanh(impuls),anlauf,spannung,atmen,
      ort:gewicht>0?lage/gewicht:0,gewicht:ease(gewicht/.44)};
  }
  // Nur echte Anschläge markieren, keinen alten Griff über die Pause
  // hinweg. Bei Einzelnoten in der Lupe genau die gewählte Saite zeigen.
  function hinweis(hit,items){
    if(!anzeige)return null;
    if(speech||!items.length)return anzeige.aus();
    if(detail){
      const c=items[0].c;
      if(!chord(c)&&!SAITE[detail.symbol])return anzeige.aus();
      return anzeige.zeige(c,Math.max(0,detail.offset),detail.einzeln);
    }
    if(line?.saite){
      const {nr,bund}=line.saite;
      return anzeige.zeige(Links.einzel(nr,bund),0);
    }
    const code=line?hit.before:items[0].c;
    if(!code||line&&hit.since>=.66)return anzeige.aus();
    // Bei einem Korpusschlag zählt in der Griffkamera die linke Hand.
    // Den wirklich gehaltenen Griff zeigen, auch wenn der gleiche Tap
    // im nächsten Takt über einem anderen Akkord liegt.
    if((view==='links'||view==='ich')&&/^[KTgNSXF]$/.test(code)){
      if(hit.from!==hit.to&&hit.mix>0&&hit.mix<1)return anzeige.aus();
      return anzeige.zeige(hit.mix===1?hit.to:hit.from,Infinity);
    }
    return anzeige.zeige(code,line?hit.since:Infinity);
  }
  let ausgeliehen=false;
  function paint(){
    if(ausgeliehen)return;
    halt();
    if(view==='bild'||!scene||window.GriffTrainer?.offen)return;
    const p=detail||line||still;
    if(!p){anzeige?.aus();return}
    const now=(speech||line)?(line?.now||Sound.audible)():0;
    const gezupft=line?.saite;
    const alter=gezupft?.start==null?Infinity:Math.max(0,Sound.audible()-gezupft.start);
    const elapsed=now-((speech||line)?.start??0);
    if(line?.bis!=null&&elapsed>=line.bis){stop();return}
    let t=detail?detail.offset:line?elapsed:0;
    if(p.loop&&t>=p.period)t%=p.period;
    // Beim ersten Durchgang gibt es noch keinen Schlag aus der letzten Runde.
    const items=p.loop&&elapsed<p.period?p.first:p.items;
    let hit=locate(t,items);
    // Nur Rundungsfehler an der Taktgrenze ausgleichen. Ein Vorziehen
    // um ein halbes Bild würde den Finger kurz vor dem Ton versetzen.
    if(!detail&&hit.after&&hit.until<1e-7)hit=locate(t+hit.until+1e-8,items);
    try{
      // Auch beim Einzählen dem tatsächlich gespielten Ausschnitt folgen.
      let voice=speech?.id, stamp=elapsed;
      if(line?.numbers&&elapsed<0){
        const phase=4+elapsed*p.speed;
        const word=line.numbers[Math.max(0,Math.floor(phase))];
        if(word){
          voice=word.id;
          stamp=phase<0?-1:word.offset+(phase%1)*word.rate/p.speed;
        }
      }
      const talking=voice!==undefined;
      const count=!!(talking&&line&&elapsed<0);
      // Einzelne leise Taps beginnen direkt über dem Schlagbrett.
      // Dieselben Gelenkbahnen bis zum Originalkontakt mit verkürztem Ausholen.
      const einzeln=detail&&!talking&&/^[TgN]$/.test(detail.symbol);
      const tapLoop=!detail&&!speech&&/^[TgN.]+$/.test(current);
      const lehrer=view==='lehrer'||(detail&&speech);
      const ruhend=lehrer&&!line&&!speech&&!detail;
      const anweisung=speech&&!reduce.matches?erklaeren(speech,elapsed):null;
      const zeigen=anweisung&&speech.beispiel?locate(elapsed,speech.beispiel):null;
      if(speech?.markieren&&speech.beispiel){
        const nr=zeigen&&zeigen.since<.38?speech.beispiel.length-1-
          speech.beispiel.filter(s=>s.t>elapsed).length:-1;
        if(nr!==speech.aktiv){
          speech.aktiv=nr;
          speech.markieren(nr,zeigen?.before);
        }
      }
      const bewegung=idleTime();
      // Dieselbe Anschlussbewegung in allen Kameras. Beim Kameraschnitt
      // weder den laufenden Griff noch die Rückkehr nach dem letzten Ton kappen.
      const folge=(!detail||speech)&&!reduce.matches&&!line?.standbild;
      if(!folge)ausgang=null;
      const coach=folge?Object.assign(uebergang(line||speech||still,line?elapsed:bewegung,-elapsed),anweisung):null;
      const armweg=(zeit,k)=>{
        if(!einzeln&&!tapLoop)return zeit;
        const max=k==='g'?.030:k==='T'?.031:.039;
        const u=Math.min(1,zeit/.175);
        return max*u*(2-u);
      };
      // Bei einer Folge bleiben die Finger nahe am Schlagbrett. Der Wechsel
      // der Beschriftung in der Mitte des Wegs verändert die Hand nicht.
      // Auch in einem gemischten Takt denselben kurzen Weg zwischen
      // zwei Kuppenschlägen verwenden wie in der reinen Tap-Übung.
      const kuppen=k=>k==='T'||k==='g'||k==='N';
      const hand=line&&!talking?rueckfederung(hit):hit;
      const paar=line&&kuppen(hit.before)&&kuppen(hit.after)?
        {von:hit.before,zu:hit.after,u:tapPhase(hand.since,hand.until)}:einzeln&&detail.folge;
      const bogen=paar&&paar.von==='g'&&paar.zu==='g'?.057:.112;
      const lupe=detail?.griff;
      const right=zeigen?Rechts.pose(zeigen.before,zeigen.after,zeigen.since,zeigen.until,1,coach):
        speech||ruhend?Rechts.pose(null,null,10,10,1,coach):
        lupe?.frei?einzelton(lupe,t):
        paar?.von?Rechts.pose(paar.von,paar.zu,bogen*paar.u,bogen*(1-paar.u),1,coach):
        Rechts.pose(hit.before,hit.after,armweg(hand.since,hit.before),armweg(hand.until,hit.after),tapLoop?1:p.speed,coach);
      const griff=lupe?.ziel||(hit.mix<.5?hit.from:hit.to);
      const umgreifen=coach?.blend<1&&ausgang.griff&&ausgang.griff!==griff;
      // Die angeschlagene Note kurz halten. Dann den Druck lösen und
      // die nächste Lage vorbereiten, ohne den Folgeton niederzudrücken.
      const loesen=lupe?.frei&&t>0&&!talking;
      // Über die ganze Gruppe dämpfen. Nur der freie kleine Finger
      // bewegt sich verzögert mit dem Impuls von Ballen oder Kuppen.
      const federzeit=Math.min(.28,hit.since+hit.until);
      const locker=line&&!talking&&!reduce.matches&&hit.before&&hit.since<federzeit?
        (hit.before==='K'?.94:hit.before==='g'?.12:.44)*Math.sin(Math.PI*hit.since/federzeit)**2:0;
      const left=loesen?Links.pose(lupe.ziel,lupe.weiter||lupe.frei,
          ease((t-.105)/.43)*(lupe.weiter?.65:1)):
        lupe&&lupe.ziel!=='R'?
        Links.pose(lupe.von,lupe.ziel,(t+.34)/(detail.symbol==='X'?.24:.30)):
        umgreifen?greife(ausgang.griff,griff,coach.blend):
        greife(hit.from,hit.to,hit.mix,einzeln&&!detail.folge?(-t-.17)/.23:0,locker);
      if(coach){ausgang.angles=coach.angles;ausgang.links=umgreifen&&coach.blend<.5?ausgang.griff:griff}
      const custom=talking&&window.Unterricht?.clip(voice);
      const curves=voice>=141?window.Drumminglippen:voice>=133?window.Snaplippen:voice>=81?window.Perclippen:window.Lippen;
      const face=custom ? Lehrerlippen.pose(custom.lip,stamp,voice) : talking&&curves ? curves.pose(voice,stamp) : {jaw:0,wide:0,round:0,closed:0};
      // Der Einzähler beginnt vier Viertel vor dem Musikstart. Beide
      // verwenden die Audiouhr, auch bei ausgelassenen Bildschirmbildern.
      const time=detail&&!speech?detail.offset+.7:Math.max(0,count?4/p.speed+elapsed:elapsed);
      const phrase=count?0:talking?voice:0;
      // Bei den älteren Spuren ohne eigenen Akzent den Kopf an einer
      // breiteren Silbenhüllkurve führen. Lippen bleiben bildgenau.
      let stress=face.accent;
      if(talking&&curves&&!custom&&stress==null){
        const near=dt=>curves.pose(voice,Math.max(0,stamp+dt)).jaw||0;
        stress=Math.min(1,.26*near(-.12)+.39*near(-.06)+.47*face.jaw+.39*near(.06)+.26*near(.12));
      }
      const beat=line?time*p.speed:0;
      // Der Akzent hängt von der Position des Tons im Takt ab. Er federt
      // kurz nach dem Kontakt zurück, auch bei ausgelassenen Bildern.
      const gewicht=(k,b)=>k==='g'?.15:k==='K'?1:k==='N'||k==='S'?.84:
        Math.abs(b-Math.round(b))<.001?.82:.42;
      const anschlag=hit.since/.075;
      const accent=talking ? Math.min(1,face.jaw*.6+face.wide*.2) :
        line&&hit.before ? anschlag*Math.exp(1-anschlag)*gewicht(hit.before,beat-hit.since*p.speed) : 0;
      const vorgriff=line&&hit.after?ease(1-hit.until/.25)*gewicht(hit.after,beat+hit.until*p.speed):0;
      const snapLesson=detail?detail.symbol==='X':current.includes('X');
      const snap=snapLesson&&!ruhend&&(!talking||count)&&Rechts.snap ? Rechts.snap(hit.before,hit.after,hit.since,hit.until,p.speed) : null;
      const solo=detail?!!SAITE[detail.symbol]:/[0-6]/.test(current);
      const untilStart=Math.max(0,-elapsed);
      const cycleTime=line&&elapsed>=0?elapsed%line.cycle:elapsed;
      const listen=!!line&&cycleTime>=line.listenAt;
      const listenDelay=!line?Infinity:!listen?line.listenAt-cycleTime:
        line.listenAt>0&&elapsed-cycleTime+line.cycle<line.duration?line.cycle-cycleTime:Infinity;
      const motionTime=detail&&!speech?time:bewegung;
      const ziel=anweisung?(anweisung.fret?.91:-.58):solo?.68+.29*hit.fokus:-.55+1.44*hit.fokus;
      const vormachen=zeigen?.before&&zeigen.since<.17;
      const u=(motionTime-reactionAt)/.56;
      let reaction=0;
      if(listen&&!reduce.matches&&u>=0&&u<1){
        // Auch bei niedriger Bildrate den höchsten Punkt der Geste zeigen.
        const peak=!peaked&&u>=.5;
        reaction=direction*(peak?1:Math.sin(Math.PI*u)**2);
        if(peak||u>=.42)peaked=true;
      }
      const reaktion=ausdruckNachVersuch(motionTime);
      scene.draw(detail&&speech?'lehrer':view,right,left,{time,beat,phrase,stress,snap,snapLesson,talk:talking,solo,accent,...face,
        bewegung:line&&items.length&&!talking&&!reduce.matches?ausdruck(items,hit,p.speed):null,
        motionTime,listen,listenDelay,countIn:count,untilStart,reaction,speed:p.speed,tapLoop,
        reaktion,jubel:reaktion?.jubel||0,anfeuern:reaktion?.anfeuern||0,
        continuous:!!(line||speech)&&!detail,idle:!detail&&!line&&!speech,reduce:reduce.matches,
        pullback:count&&!reduce.matches?Math.max(0,Math.min(1,(time*p.speed-1.75)/2.2)):0,
        makro:anzeige?.kamera?.(!detail&&(view==='links'||view==='ich'||view==='rechts')),
        griffProjektion:anzeige?.zeigePunkte?.(view,hit,line?.standbild&&line.tippen&&view!=='rechts'?
          (hit.mix===1?hit.to:hit.from):!line&&items[0]?.c,
          !!(detail||speech||talking||!items.length),umgreifen,line?.tippen,gezupft?.nr),
        tonspur:hinweis(hit,items),
        klang:gezupft?(alter<.66&&!reduce.matches?[{nr:gezupft.nr,bund:gezupft.bund,alter,solo:true}]:null):
          !talking&&(line||detail)&&(!reduce.matches||detail)?saiten(items,hit,detail):null,
        ziel,vorgriff,anweisung,playing:!!line,detail:speech?null:detail,
        impact:vormachen?zeigen.before:line&&!talking&&!reduce.matches?hit.before:null,
        since:vormachen?zeigen.since:hit.since});
    }catch(e){disable();return}
    if(line?.standbild){
      if(alter<.66&&!reduce.matches)raf=requestAnimationFrame(paint);
      return;
    }
    // Auch das Ausfedern mit der Bildrate des Displays zeichnen.
    const rueckweg=!detail&&!reduce.matches&&ausgang?.modus===still&&idleTime()-ausgang.zeit<.31;
    if((line||speech||rueckweg||antwort)&&!Sound.paused())raf=requestAnimationFrame(paint);
    else if(!detail&&!reduce.matches&&sichtbar&&document.visibilityState==='visible'&&!Sound.paused())
      idle=setTimeout(()=>{idle=0;raf=requestAnimationFrame(paint)},50);
  }
  // Nur nach einem natürlichen Ende ausschwingen lassen. Ein manueller
  // Stopp und ein Lektionswechsel müssen auch die Restbewegung abbrechen.
  function ausklingen(){
    const ende=line?.items.at(-1);
    if(!ende||line.loop||view==='bild'||reduce.matches||!/^([ph]|[EAD])/.test(ende.c)){stop();return}
    line.bis=ende.t+.66;
    paint();
  }
  function einzelanschlag(k,start,bpm){
    antwort=null;
    if(detail||speech||view==='bild'||reduce.matches||!scene)return;
    const items=data(k,1,1);
    if(!items.length)return;
    const alt=line?.einzel&&line.items.at(-1);
    if(alt&&start>=line.start&&start-line.start<.65)items.unshift({...alt,t:line.start-start});
    line={items,start,first:items,speed:bpm/60,bis:.66,einzel:true,cycle:1,duration:1,listenAt:Infinity};
    paint();
  }
  function reset(pattern,bpm,steps,defer=false){
    antwort=null;
    if(line?.bis!=null){line=null;halt()}
    current=pattern;
    const dt=240/bpm/steps,items=data(pattern,dt,1);
    // Auch ein leerer Takt ersetzt die vorherige Griffanzeige.
    const offset=items[0]?.t??0;
    for(const e of items)e.t-=offset;
    still={items,speed:bpm/60};
    if(!defer)paint();
  }
  function run(pattern,bpm,clock,repeat,turn={}){
    antwort=null;
    reactionAt=-Infinity;
    const {start,interval,steps=Math.round(240/(bpm*clock.interval))}=clock;
    line={start,now:clock.now,standbild:clock.standbild,tippen:clock.tippen,saite:clock.saite,
      numbers:clock.numbers,speed:bpm/60,items:data(pattern,interval,repeat,steps,clock.offset,clock.haltung),
      first:data(pattern,interval,2,steps,clock.offset,clock.haltung),period:interval*pattern.length,loop:repeat===Infinity,
      cycle:(turn.cycle||repeat)*pattern.length*interval,duration:repeat*pattern.length*interval,
      listenAt:(turn.play??Infinity)*pattern.length*interval};
    // Bei importierten Melodien liegen die Einsätze zwischen den Rasterpunkten.
    if(repeat===1 && clock.zeiten?.length===line.items.length){
      line.items.forEach((ton,i)=>{ton.t=clock.zeiten[i];});
    }
    speech=null;
    if(view==='bild'&&!forced&&window.Nah)show('lehrer');
    else paint();
  }
  function speak(id,start,dauer,markieren){
    line=null;speech={id,start,markieren,aktiv:-1,...vortrag(id,dauer)};
    paint();
  }
  function stop(holdFrame=false,ausgesprochen=false){
    const moving=speech||line||antwort;
    if(!ausgesprochen)antwort=null;
    speech=line=null;
    if(holdFrame){halt()}
    else if(moving)paint();
  }
  // Die Lupe verwendet dieselben Handdaten und denselben WebGL-Kontext.
  // Der Regler legt direkt den Zeitpunkt auf der originalen Gelenkbahn fest.
  const soloRest=k=>SAITE[k]?SAITE[k].pose[0]+'0':'R';
  function inspect(symbol,offset,project,failed,folge=false,griff=null,links=false,zoomziel=null,auszug=null){
    const first=!detail;
    if(first||detail.symbol!==symbol){
      const prior=first?view:detail.prior;
      detail={symbol,prior,items:data(symbol,1,1),speed:1,project,failed,offset};
    }
    detail.tonZeit=auszug?.alter;detail.viertel=!!auszug?.viertel;detail.einzeln=auszug?.nr;detail.welle=!!auszug?.welle;
    detail.offset=offset;detail.folge=folge;detail.zoomziel=zoomziel;
    detail.griff=griff||griffAn(symbol,0);
    if(first)show(detail.prior==='ich'?'ich':links||SAITE[symbol]?'links':'rechts');
    else paint();
  }
  function leave(){
    if(!detail)return;
    const {prior}=detail;
    detail=null;
    show(forced?'bild':prior);
  }
  // Nur für die Dauer der Wechselübung eine Nahaufnahme wählen.
  function wechselblick(seite){
    const alt=view,wahl=manual;
    if(!forced&&view!=='bild'&&view!=='ich')show(seite,false,true);
    return ()=>{
      manual=wahl;
      if(!forced&&alt!=='bild'&&view!==alt)show(alt,false,true);
    };
  }
  function closeView(){
    antwort=ausgang=speech=line=null;
    forced=manual=false;
    if(window.Nah)show('lehrer',false,true);
  }
  perspective.onclick=()=>{manual=forced=false;show('lehrer')};
  canvas.addEventListener('webglcontextrestored',()=>{if(!scene)perspective.click()});
  for(const b of document.querySelectorAll('[data-cam]'))b.onclick=()=>show(b.dataset.cam,true);
  canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();disable()});
  window.addEventListener('resize',()=>{if(view!=='bild'&&!line)paint()});
  function prepare(talk=false,close=false,followingVoice=false,defer=false){
    if(!manual&&!forced&&(talk||view==='bild'||(followingVoice&&close))){
      show(close?'rechts':'lehrer',false,defer);
    }
    return view!=='bild'&&!reduce.matches;
  }
  // Das Öffnen der grossen Ansicht wechselt weder den Takt noch die Tonspur.
  function gross(){
    if(view==='bild')show('lehrer',true);
    else paint();
  }
  // Den vorhandenen Renderer ausleihen. Im Trainer pausiert die Hauptansicht.
  // Schräg von der Halsseite: Fingerkuppen bzw. Plektrum und Saiten sind
  // zugleich zu sehen. Von vorn zeigen die Finger auf die Kamera.
  function handblick(plektrum,nah){
    const mitte=plektrum?[11.6,.1,2]:[11,.5,2.2];
    return plektrum?{yaw:-.75,pitch:.13,mitte:nah?[12.9,.8,1.8]:mitte,breite:nah?13.5:19,hoehe:nah?10.5:14.5}:
      {yaw:-.62,pitch:-.31,mitte:nah?[11.8,-.6,1.8]:mitte,breite:nah?13:20,hoehe:nah?9.5:15.5};
  }
  function griffplatz(ziel){
    if(!scene&&window.Nah)show('lehrer',false,true);
    if(ausgeliehen||!scene||!anzeige||!canvas.parentNode)return null;
    ausgeliehen=true;
    halt();
    const home=canvas.parentNode,anker=canvas.nextSibling,unsichtbar=canvas.hidden;
    const rechts=Rechts.pose(null,null,10,10);
    anzeige.kamera(false);anzeige.aus();anzeige.verbergen();
    ziel.append(canvas);
    canvas.hidden=false;
    let offen=true;
    return {
      zeichnen({blick,von,nach,mix,spur,tippen,fokus,nah,zupfer,klang,spiel}){
        if(!offen)return;
        const links=Links.pose(von,nach,mix);
        const hit={from:von,to:nach,mix,...spiel?.anschlag};
        const griffProjektion=anzeige.zeigePunkte(blick,hit,!!tippen,blick==='rechts'&&!spiel,mix>0&&mix<1,tippen,fokus);
        const hand=spiel?.hand||(blick==='rechts'&&zupfer?zupfer.plektrum?Rechts.plektrum(zupfer.plektrum,zupfer.danach,zupfer.seit,zupfer.bis):
          Rechts.zupfen(zupfer,zupfer.phase,zupfer.speed):rechts);
        scene.draw(blick,hand,links,{time:zupfer?.phase||0,beat:0,speed:zupfer?.speed||1,reduce:reduce.matches,
          continuous:!!klang,klang,tonspur:spur,makro:nah,griffProjektion,
          handblick:blick==='rechts'&&!spiel?handblick(hand.plektrum,nah):null,...spiel?.koerper,
          bewegung:reduce.matches?null:spiel?.koerper.bewegung});
      },
      freigeben(){
        if(!offen)return;
        offen=ausgeliehen=false;
        anzeige.verbergen();
        home.insertBefore(canvas,anker?.parentNode===home?anker:null);
        canvas.hidden=unsichtbar;
        paint();
      }
    };
  }
  // Im Live-Fenster dieselbe 3D-Szene und nur einen WebGL-Kontext nutzen.
  function dock(target){
    const prior={view,forced,current,still};
    const home=canvas.parentNode, anchor=canvas.nextSibling;
    target.append(canvas);
    const camera=name=>{show(name);return !canvas.hidden};
    return {camera,release(){
      stop();
      home.insertBefore(canvas,anchor);
      current=prior.current;still=prior.still;forced=prior.forced;
      show(prior.view);
    }};
  }
  return {reset,run,stop,ausklingen,einzelanschlag,react,rueckblick,closeView,prepare,speak,gross,dock,griffplatz,griffAn,inspect,leave,wechselblick,griffmitte,wake:paint};
})();
