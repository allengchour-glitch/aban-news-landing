/* Daniels kurze Nachbesprechung. Zeitangaben kommen aus dem Test, die
   Schlagarten aus der Aufgabe. Im Verlauf stehen nur verdichtete Messwerte. */
window.ProfiCoach=(()=>{
  'use strict';
  const pulse={all:'Viertel',back:'2 und 4',gap:'Taktpause',off:'Klick aus'};
  const figuren=[
    ['Die Drei verschieben','Klopfe die Drei im zweiten Takt ganz leise. Der Kick kommt erst auf „und“. Halte die Vier fest.'],
    ['Den Snap vorziehen','Zähle die Viertel mit dem Fuss. Der Snap wandert von „3 und“ auf „2 und“. Lass die Snare auf der Vier stehen.'],
    ['Triolen umlegen','Sprich „drei te le“. Spiele den Tap erst auf „le“, dann auf „te“. Vergleiche die Lücke zur Snare.'],
    ['Eine lautlose Drei','Lass den Fuss in Takt 2 auf drei landen. Spiele den Kick erst auf „und“, die Snare wieder auf vier.'],
    ['Über die Taktgrenze','Übe das letzte „le“ mit dem Snap und lande direkt auf der nächsten Eins mit dem Ballen.'],
    ['Griffwechsel vorziehen','Spiele nur die Akkorde. In Takt 1 kommt Am auf „3 und“, in Takt 2 Em auf „3 e“. Ergänze dann die Snare.'],
    ['Akzente verschieben','Spiele den ersten Kick auf eins. In Takt 2 bleibt die Eins stumm und der Kick kommt auf „e“. Der Fuss bleibt auf der Eins.'],
    ['Snap gegen Slap','Wechsle auf „2 und“ vom gezupften Snap zum Daumen-Slap. Lass den Abstand zur nächsten Vier unverändert.']
  ];
  const schlag={K:'Kick',N:'Snare',S:'Slap',X:'Snap',g:'Leiser Tap',T:'Tap',A:'Am',E:'Em',D:'D'};
  const hand={K:'Lass den Ballen direkt zurückfedern.',N:'Führe die Kuppen gemeinsam zum Schlagbrett.',S:'Lass den Daumen locker auf die gedämpfte Basssaite fallen.',X:'Zieh die Basssaite nur leicht vom Griffbrett weg.',g:'Bleib mit den Kuppen dicht am Holz.',A:'Bereite Am vor und streiche ab der A-Saite.',E:'Bereite Em vor und spiele die vier hohen Saiten.',D:'Halte den D-Griff bereit und beginne auf der D-Saite.'};
  const median=values=>{
    if(!values.length)return null;
    const v=values.slice().sort((a,b)=>a-b),i=Math.floor(v.length/2);
    return (v[i]+v[v.length-1-i])/2;
  };
  function ort(index,steps,bar){
    const pos=index%steps,u=steps/4;
    const silbe=({8:['',' und'],12:['',' te',' le'],16:['',' e',' und',' a']})[steps][pos%u];
    return 'Takt '+(bar==='b'||index>=steps?2:1)+' · '+(1+Math.floor(pos/u))+silbe;
  }
  // Vergleich der ersten 18 ms je Anschlag. Keine Aussage zur absoluten
  // Lautstärke oder zur gespielten Technik. Übersteuerung verwirft den Vergleich.
  function dynamik(pattern,result,pegel){
    if(!pegel)return null;
    const leicht=[],laut=[];
    for(const {index,delta} of result){
      const c=pattern[index];
      if(c!=='g'&&c!=='N')continue;
      const v=pegel[index];
      if(delta==null||!Number.isFinite(v)||v<=0)return null;
      (c==='g'?leicht:laut).push(v);
    }
    if(Math.min(leicht.length,laut.length)<2)return null;
    return Math.round(20*Math.log10(median(laut)/median(leicht)));
  }
  function analyse({nr,bar,method,lesson,measurement,log,pair,nextBpm}){
    const {result,extra,exact=.055,bpm,klang,pegel,puls='all'}=measurement;
    const pattern=bar==='ab'?lesson.a+lesson.b:lesson[bar],steps=lesson.a.length;
    const hits=result.filter(x=>Number.isFinite(x.delta));
    if(!hits.length)return null;
    const ms=x=>x.delta*1000;
    const werte=hits.map(ms),mitte=median(werte),n=hits.length;
    const streu=n>=4?Math.round(median(werte.map(t=>Math.abs(t-mitte)))):null;
    const vorher=log.slice(-5).reverse().filter(x=>x.bpm===bpm&&x.puls===puls&&x.pc);
    const probleme=result.filter(x=>x.kind!=='ok');
    const wieder=x=>vorher.slice(0,2).filter(v=>Array.isArray(v.pc.fehler)&&v.pc.fehler.includes(x.index)).length;
    const rang=x=>wieder(x)*1000+(x.delta==null?500:Math.abs(ms(x)));
    const stelle=probleme.slice().sort((a,b)=>rang(b)-rang(a))[0];
    const sauber=!probleme.length&&!extra.length;
    const gleich=n>=4&&streu<=12&&Math.abs(mitte)>Math.max(24,exact*600)&&
      werte.filter(t=>Math.abs(t-mitte)<=20).length>=.8*n;
    // Drei Gruppen und zwei Schritte in dieselbe Richtung. Ein einzelner
    // Ausreisser am Ende soll kein vermeintliches Tempo-Problem erzeugen.
    let drift=0;
    if(n>=6&&n>=.8*result.length&&!extra.length&&hits.at(-1).index-hits[0].index>=steps/2){
      const k=Math.floor(n/3),a=median(werte.slice(0,k)),b=median(werte.slice(k,-k)),c=median(werte.slice(-k));
      if(Math.abs(c-a)>=34&&(c-b)*(b-a)>0&&Math.min(Math.abs(c-b),Math.abs(b-a))>=8)drift=Math.round(c-a);
    }
    const akkord=Object.values(klang||{}).find(x=>x.ist&&x.ist!=='?'&&x.soll!==x.ist);
    const db=method==='mic'&&!extra.length?dynamik(pattern,result,pegel):null;
    const fehler=probleme.map(x=>x.index);
    const takte=steps===12?'eins te le':steps===16?'eins e und a':'eins und';
    let index=stelle?.index??hits.slice().sort((a,b)=>Math.abs(ms(b)-mitte)-Math.abs(ms(a)-mitte))[0].index;
    let titel,tipp,id;
    let weiter={bpm:nextBpm,puls,label:'Nochmal · '+nextBpm+' BPM'};
    const ruhiger=()=>{
      const b=Math.max(30,bpm-8);
      if(b<bpm)weiter={bpm:b,puls,label:'Ruhiger · '+b+' BPM'};
    };
    if(extra.length){
      id=962;titel=extra.length===1?'Ein zusätzlicher Anschlag':extra.length+' zusätzliche Anschläge';
      tipp=method==='mic'?'Nutze Kopfhörer. Klopfe erst nur die Hauptschläge und lass die Pausen frei.':'Geh das Raster einmal stumm durch. Drück pro Farbfeld nur die passende Taste.';
      if(extra.length>=2)ruhiger();
    }else if(stelle?.delta===null||stelle&&wieder(stelle)&&!gleich&&!drift){
      const wiederholt=wieder(stelle)>0;
      id=wiederholt?960:961;
      titel=(wiederholt?'Wieder hier · ':'')+schlag[pattern[index]]+' '+(stelle.delta===null?'fehlt':Math.round(Math.abs(ms(stelle)))+' ms '+(stelle.delta<0?'früh':'spät'));
      tipp=(wiederholt?(index%steps<steps/4?'Nimm die Vier als Anlauf. ':'Starte einen Schlag davor. '):'Sprich die Zählzeit mit. ')+hand[pattern[index]];
      if(wiederholt||probleme.length>1)ruhiger();
    }else if(drift){
      id=drift<0?963:964;index=hits.at(-1).index;
      titel='Gegen Ende '+Math.abs(drift)+' ms '+(drift<0?'früher':'später');
      tipp=puls==='gap'?'Zähle im stummen Takt die Viertel mit dem Fuss. Halte auch die letzte Pause aus.':
        'Halte den Fuss auf den Vierteln. Sprich „'+takte+'“ bis zum Ende weiter.';
      if(!sauber)ruhiger();
    }else if(gleich){
      id=966;titel='Stabil · '+Math.round(Math.abs(mitte))+' ms '+(mitte<0?'vor':'hinter')+' dem Puls';
      tipp='Ein gleichbleibender Versatz kann am Gerät liegen. Teste mit Kabelkopfhörern, bevor du deine Bewegung änderst.';
    }else if(stelle){
      id=stelle.delta<0?972:973;
      titel=schlag[pattern[index]]+' · '+Math.round(Math.abs(ms(stelle)))+' ms '+(stelle.delta<0?'zu früh':'zu spät');
      tipp=(stelle.delta<0?'Lass die vorige Zählzeit ganz ausklingen. ':'Bereite den Wechsel früher vor. ')+hand[pattern[index]];
      if(probleme.length>=2)ruhiger();
    }else if(akkord){
      id=971;index=akkord.index;titel=akkord.soll+' gesucht · '+akkord.ist+' gehört';
      tipp='Der Rhythmus passt. Spiele den Griff Saite für Saite und prüfe jeden Ton.';
    }else if(streu>=17){
      id=965;titel='Im Raster · Abstände schwanken';
      tipp='Zähle „'+takte+'“ ganz leise. Spiele ein zweites Mal mit kleinerer Handbewegung.';
    }else if(db!==null&&db<4){
      id=974;index=pattern.indexOf('g');titel='Mehr Kontrast für die Snare';
      tipp='Lass die leisen Tipps zurücktreten. Spiele die Snare entspannt mit etwas mehr Weg.';
    }else{
      id=967;titel=pair?'Zwei saubere Timing-Runden':'Timing sitzt';
      tipp=bar==='ab'?figuren[nr][1]:lesson.finger;
      if(pair&&nextBpm>bpm)weiter.label='Weiter · '+nextBpm+' BPM';
      else if(pair&&bar!=='ab'){
        weiter={ganz:true,label:'Beide Takte verbinden'};
        tipp='Spiele über die Taktgrenze. Zähle die letzte Unterteilung vor der Eins mit.';
      }else if(pair&&puls==='all'){
        id=968;weiter={puls:'back',bpm,label:'Nur 2 und 4'};
        tipp='Lass die Eins und die Drei innerlich weiterlaufen. Spiele beide Takte noch einmal.';
      }else if(pair&&puls==='back'){
        id=969;weiter={puls:'gap',bpm,label:'Taktpause üben'};
        tipp='Takt 2 ohne Klick. Achte auf den Abstand vom letzten Anschlag zurück zur Eins.';
      }else if(pair){
        const ziel=[2,4,3,5,6,7,0,1][nr];
        id=970;weiter={ziel,label:'Weiter · Übung '+(ziel+1)};
        tipp='Übertrage den Puls auf „'+figuren[ziel][0]+'“. Höre zuerst zu.';
      }
    }
    // Das Angebot zum Feinschliff bleibt freiwillig. Die Tempoleiter
    // bewahrt ihre eigene, ausschliesslich zeitbezogene Wertung.
    if(sauber&&id!==967&&weiter.bpm>bpm)weiter={puls,bpm,label:'Festigen · '+bpm+' BPM'};
    const alt=vorher[0]?.pc?.streu;
    const trend=Number.isFinite(alt)&&streu!==null&&vorher[0].pc.n===n?streu-alt:null;
    const fokus=[960,961,971,972,973,974].includes(id)?ort(index,steps,bar):figuren[nr][0];
    return {id,titel,tipp,index,fokus,weiter,trend,db,streu,n,fehler,drift};
  }
  function zuletzt(data,nr,bar){
    const alle=['pad','mic'].flatMap(method=>Profi.read(data,nr,bar,method).log.map(x=>({...x,method})));
    return alle.filter(x=>typeof x.pc?.titel==='string'&&typeof x.pc?.tipp==='string').sort((a,b)=>b.at-a.at)[0];
  }
  function karte(root,pc,result,probe,weiter,besprechen){
    const add=(tag,parent,text,cls)=>{
      const e=document.createElement(tag);
      if(cls)e.className=cls;
      if(text)e.textContent=text;
      parent.append(e);return e;
    };
    const box=add('div',root,'','pcBefund');
    add('small',box,'Daniel · '+pc.fokus);
    add('b',box,pc.titel);
    add('p',box,pc.tipp);
    const diagramm=add('div',box,'','pcSpur');
    diagramm.setAttribute('aria-hidden','true');
    for(const x of result){
      const e=add('i',diagramm,x.delta===null?'×':'',x.kind);
      e.style.setProperty('--lage',Math.max(-17,Math.min(17,(x.delta||0)*230))+'px');
      if(x.index===pc.index)e.classList.add('ziel');
    }
    const differenz=pc.trend===null||!pc.trend?'':' · '+Math.abs(pc.trend)+' ms '+(pc.trend<0?'enger':'breiter')+' als zuvor';
    add('span',box,'Oben spät · Mitte im Puls · Unten früh','pcLegende');
    if(pc.streu!==null)add('span',box,'Streuung '+pc.streu+' ms'+differenz,'pcZahl');
    if(pc.db!==null)add('span',box,'Snare zu leisem Tap am Mikrofon ≈ '+(pc.db>0?'+':'')+pc.db+' dB','pcZahl');
    const leiste=add('div',box,'','pcWahl');
    for(const [label,klasse,aktion] of [['Langsam üben','pcProbe',probe],[pc.weiter.label,'pcWeiter',weiter]]){
      const btn=add('button',leiste,label,klasse);
      btn.type='button';btn.onclick=()=>aktion(btn);
    }
    if(besprechen&&window.FragDaniel){
      const frage=add('button',box,'Meine Runde mit Daniel besprechen','pcFrage');
      frage.type='button';frage.onclick=besprechen;
    }
  }
  return Object.freeze({analyse,karte,zuletzt,pulse,figuren});
})();
