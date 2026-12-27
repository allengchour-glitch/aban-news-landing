/* Noten lesen. Alle Formen einschliesslich des G-Schlüssels sind hier konstruiert.
   Tonhöhen in wissenschaftlicher Oktavzählung, mit deutschem H. */
(() => {
  'use strict';
  const notes = [];
  // Index 7 = unterste Linie, geschrieben E4, klingend E3.
  [[0,1,3],[0,2,3],[0,2,3],[0,2],[0,1,3],[0,1,3,5]].forEach((frets,j) => {
    for(const fret of frets){
      const i=notes.length, name='EFGAHCD'[i%7], octave=2+Math.floor((i+2)/7);
      notes.push({i,name,octave,string:6-j,fret});
    }
  });
  const tips=[
    'Das tiefe E liegt direkt unter der dritten Hilfslinie.',
    'Von unten nach oben heissen die Linien E, G, H, D und F.',
    'In den vier Zwischenräumen liegen F, A, C und E.',
    'Die kleine 8 unter dem Schlüssel zeigt, dass die Gitarre eine Oktave tiefer klingt.',
    'Zwei Achtelnoten dauern zusammen so lang wie eine Viertelnote.'
  ];
  const css=`<style>
    .nr{font-size:14px;line-height:1.45;margin-top:14px}
    .nr>*+*{margin-top:12px}
    .nr button{white-space:normal;line-height:1.25;padding:5px 8px;min-width:0;min-height:42px;font-size:14px;background:var(--soft);border:1px solid transparent}
    .nr button:active,.nr .right,.nr [aria-pressed=true]{color:var(--green);background:#2c3c29;border-color:#b8f67261}
    .nr .wrong{color:#ffbbad;background:#422f2a;border-color:#ffbbad60}
    .nr button:disabled{opacity:1}
    .nr .nr-row{display:flex;gap:5px;align-items:stretch}
    .nr .nr-row button{flex:1}
    .nr .nr-tabs{border-bottom:1px solid var(--line);padding-bottom:8px}
    .nr .nr-tabs button{background:none;border:none;font-size:13px;padding:4px;min-height:35px}
    .nr .nr-tabs [aria-pressed=true]{background:var(--soft)}
    .nr .nr-score{display:block;position:relative;width:100%;padding:0;background:#0f1412;border:1px solid #37413b;border-radius:14px;overflow:hidden}
    .nr .nr-score svg{display:block;width:100%;height:auto;max-height:183px;stroke:none;fill:var(--text)}
    .nr .nr-score small{position:absolute;bottom:10px;right:11px;font-size:12px;color:var(--green);display:flex;align-items:center;gap:6px}
    .nr .nr-score small::before{content:'';border-left:8px solid currentColor;border-top:5px solid transparent;border-bottom:5px solid transparent}
    .nr .nr-caption{display:flex;align-items:center;justify-content:space-between;gap:8px}
    .nr .nr-caption>div{flex:1;text-align:center}
    .nr .nr-caption b{display:block;font-size:16px}
    .nr .nr-caption button{width:42px;font-size:20px}
    .nr button.nr-key{padding:3px 0;font-size:17px;font-weight:800;flex-direction:column;gap:2px;min-height:50px}
    .nr .nr-key small{font-size:11px;color:var(--grey)}
    .nr .nr-muted,.nr .nr-tip,.nr .nr-line{color:var(--grey);font-size:13px}
    .nr .nr-line{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap}
    .nr strong,.nr .nr-line b{color:var(--green)}
    .nr .nr-tip{display:flex;align-items:center;gap:10px;padding-top:12px;border-top:1px solid var(--line)}
    .nr .nr-tip p{flex:1}
    .nr .nr-tip button{font-size:12px;color:var(--tap);padding:5px 9px}
    .nr .nr-question{font-size:16px;line-height:1.4}
    .nr .nr-go{display:flex;width:100%;background:var(--green);color:var(--ink);font-size:15px}
    .nr .nr-level button{font-size:12px}
    .nr .nr-fit{display:flex;gap:5px}
    .nr .nr-fit i{flex:1;height:4px;border-radius:5px;background:#38453f}
    .nr .nr-error{color:#ffbc9e}
    .nr [data-beat].nr-hit{fill:var(--gold)}
    .nr .nr-tabs button{flex:1 1 auto;padding:4px 3px;min-height:38px}
    .nr .nr-tabs [data-act=live]{display:flex;gap:4px;color:var(--green)}
    .nr .nr-tabs svg{width:15px;height:15px}
    .nr-live{--well:#101512;--quality:var(--green);font-variant-numeric:tabular-nums}
    .nr-live>*+*{margin-top:10px}
    .nr .nr-levels button{padding:4px;min-height:38px;font-size:13px}
    .nr .nr-title{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:13px}
    .nr-title .nr-count{color:var(--grey);font-size:12px}
    .nr-live .nr-fit{margin-top:7px;gap:4px}
    .nr-live .nr-fit i{background:#404941;transition:background .15s}
    .nr-live .nr-fit i.done{background:var(--green)}
    .nr-live .nr-fit i.current{background:var(--gold)}
    .nr-page{position:relative;background:var(--well);border:1px solid #38453c;border-radius:15px;overflow:hidden}
    .nr-page .nr-paper{width:min(100%,348px);margin:auto;position:relative}
    .nr-paper>svg{width:100%;height:auto;stroke:none;fill:var(--text);display:block}
    .nr .nr-paper .nr-hot{position:absolute;padding:0;top:0;height:100%;width:18.3%;border:0;border-radius:7px;background:none}
    .nr .nr-paper .nr-hot:focus-visible{outline-offset:-3px}
    .nr .nr-paper .nr-hot:active{background:#ffffff12}
    .nr-live .nr-picked{fill:var(--green)}
    .nr-live .nr-later{fill:#b2beb6}
    .nr-live .nr-past{fill:var(--tap)}
    .nr-live .nr-goal{display:flex;align-items:center;justify-content:space-between;gap:7px;padding:10px 12px;border-top:1px solid #38453c}
    .nr-live .nr-goal b{display:block;line-height:1.32;font-size:14px}
    .nr-live .nr-goal small{font-size:12px;color:var(--grey);line-height:1.35;display:block;margin-top:3px}
    .nr-live button.nr-hear{flex-shrink:0;padding:4px 10px;font-size:12px;color:var(--green);gap:5px;min-height:40px}
    .nr .nr-hear svg{width:17px;height:17px}
    .nr-live .nr-mic{display:flex;align-items:center;width:100%;background:var(--green);color:var(--ink);padding:9px 5px;min-height:46px}
    .nr .nr-mic[aria-pressed=true]{background:#303a34;border-color:#536456;color:white}
    .nr-live .nr-mic[aria-pressed=true] svg{color:#ffb091}
    .nr-feedback{padding:1px 2px}
    .nr-live .nr-tone{display:flex;justify-content:space-between;align-items:baseline;flex-wrap:wrap;gap:2px 8px;color:var(--quality);font-size:14px;font-weight:800}
    .nr-live .nr-value{font-size:12.5px;font-weight:700;font-variant-numeric:tabular-nums}
    .nr-live .nr-scale{margin:12px 3px 10px;position:relative;height:7px;border-radius:6px;background:repeating-linear-gradient(to right,transparent 0 calc(10% - 1px),#101512 0 10%),linear-gradient(to right,#846448,#536054 var(--lo),#95ce69 var(--lo) var(--hi),#536054 var(--hi),#846448)}
    .nr-live .nr-scale:after{content:'';position:absolute;top:-3px;height:13px;width:1px;left:50%;background:var(--green)}
    .nr-live .nr-pin{display:block;width:5px;height:19px;border-radius:4px;position:absolute;top:-6px;background:var(--quality);transform:translateX(-50%);z-index:1;box-shadow:0 0 0 2px var(--ink);transition:left 85ms linear}
    .nr-live .nr-advice{font-size:13px;line-height:1.45;min-height:2.9em;color:var(--text)}
    .nr-live .nr-private{font-size:12px;color:var(--grey);text-align:center;margin:7px 0 0}
    .nr-live details{margin-top:10px;border-top:1px solid var(--line);padding:0 2px}
    .nr-live summary{font-size:13px;font-weight:700;cursor:pointer;color:var(--tap);padding:10px 0 0}
    .nr-live details p{margin:6px 0;font-size:13px;color:var(--grey)}
    .nr-live .nr-btns{display:flex;gap:8px;margin-top:8px}
    .nr-live .nr-btns button{flex:1;font-size:13px}
    @media(max-width:410px){
      .nr .nr-tabs{gap:2px}
      .nr .nr-tabs button{font-size:12px;padding:3px 2px}
      .nr-live .nr-goal{padding:9px}
      .nr-live button.nr-hear{padding:3px 7px;gap:4px}
    }
    @media(max-width:355px){
      .nr .nr-tabs svg{display:none}
      .nr .nr-tabs button{font-size:11.5px}
      .nr-live .nr-goal b{font-size:13px}
      .nr-live .nr-advice{font-size:12.5px}
      .nr .nr-levels button{font-size:12px}
    }
    @media(max-height:690px){
      .nr{margin-top:7px}
      .nr .nr-tabs{padding-bottom:3px}
      .nr .nr-tabs button{min-height:32px}
      .nr-live{margin-top:6px}
      .nr-live>*+*{margin-top:6px}
      .nr .nr-levels button{min-height:34px}
      .nr-page .nr-paper{max-width:230px}
      .nr-live .nr-goal{padding:6px 9px}
      .nr-live .nr-advice{line-height:1.32;min-height:2.64em}
      .nr-live .nr-scale{margin:9px 3px 8px}
      .nr-live .nr-private{font-size:11.5px;margin-top:5px}
      .nr-live .nr-mic{min-height:42px}
    }
    @media(prefers-reduced-motion:reduce){.nr-live .nr-pin,.nr-live .nr-fit i{transition:none}}
  </style>`;
  const start=[0,3,6,9,11,14];
  const pools=[[7,9,11,13,15],[7,8,9,10,11,12,13,14,15],[0,1,2,3,4,5,6,16,17]];
  const levels=['Linien','Gemischt','Hilfslinien'];
  const key=window.Schueler?.key('guitarpercussion.noten.1')||'guitarpercussion.noten.1';
  let root=null, index=9, mode='learn', timer, serial=0, level=0, answers=[], bag=[], pick=-1, choice='', record=[0,0,0], playing=false;
  function save(){
    try{localStorage.setItem(key,JSON.stringify({index,record,level}))}catch{}
  }
  function load(){
    try{
      const v=JSON.parse(localStorage.getItem(key));
      if(Number.isInteger(v.index)&&notes[v.index])index=v.index;
      if(Number.isInteger(v.level)&&pools[v.level])level=v.level;
      if(Array.isArray(v.record)&&v.record.length===3&&v.record.every(x=>Number.isInteger(x)&&x>=0&&x<=5))record=v.record;
    }catch{}
  }
  function stop(){
    ++serial;clearTimeout(timer);playing=false;
    if(root)window.Sound?.stop();
  }
  function fail(id){
    if(id!==serial||!root)return;
    stop();
    const error=root.querySelector('.nr-error');
    if(error){error.hidden=false;error.textContent='Ton konnte nicht starten. Tippe nochmals zum Abspielen.'}
    const label=root.querySelector('.nr-score small');if(label)label.textContent='Anhören';
  }
  function audio(id,f){
    try{Promise.resolve(f()).catch(()=>fail(id))}catch{fail(id)}
  }
  function tone(n){
    stop();
    audio(serial,()=>Sound.tone('n'+n.string,n.fret));
  }
  function line(x,y,x2,y2,color='#89978f',w=1.3){
    return '<path fill="none" stroke="'+color+'" stroke-width="'+w+'" d="M'+x+' '+y+'L'+x2+' '+y2+'"/>';
  }
  function label(x,y,s,size=15,color='var(--text)'){
    return '<text x="'+x+'" y="'+y+'" font-size="'+size+'" text-anchor="middle" fill="'+color+'">'+s+'</text>';
  }
  function loc(i){
    const d=i-7;
    if(d<0){
      if(d===-1)return 'Direkt unter der untersten Linie';
      const k=Math.floor(-d/2);
      return (d%2?'Unter':'Auf')+' der '+k+'. Hilfslinie unten';
    }
    if(d>8)return d===9?'Direkt über der obersten Linie':'Auf der ersten Hilfslinie oben';
    return d%2?'Im '+(d+1)/2+'. Zwischenraum von unten':'Auf der '+(d/2+1)+'. Linie von unten';
  }
  function glyph(i,x,open=false,beat=null,style=''){
    const y=96-8*(i-7),up=i<11,dir=up?-1:1;
    let out='';
    for(let d=3;d<=Math.abs(i-11)/2;d++)
      {const ly=64+(i<11?1:-1)*16*d;out+=line(x-17,ly,x+17,ly,'#e2e9e4',1.65);}
    return out+'<g '+(beat===null?'':'data-beat="'+beat+'"')+' '+(style?'class="'+style+'"':'fill="var(--green)"')+'><ellipse rx="10.5" ry="7.15" transform="translate('+x+' '+y+') rotate(-21)"/>'+
      (open?'<ellipse rx="8.6" ry="3.45" transform="translate('+x+' '+y+') rotate(-32)" fill="#0f1412"/>':'')+
      '<rect x="'+(x-dir*9.4-1.1)+'" y="'+(up?y-55:y)+'" width="2.2" height="55"/></g>';
  }
  function staff(){
    let svg='<svg viewBox="0 0 316 174" aria-hidden="true">';
    for(let j=0;j<5;j++)svg+=line(12,32+j*16,304,32+j*16);
    svg+=line(12,32,12,96)+line(304,32,304,96);
    // Eigene G-Schlüssel-Kurve mit der Spirale auf der zweiten Linie.
    svg+=`<g transform="translate(46 80)">
      <path d="M-4 12 C-24 6 -13 -16 3 -15 C22 -14 24 15 1 21 C-18 26 -35 5 -26 -15
        C-18 -34 6 -46 4 -66 C-17 -52 -7 -27 -4 -8 L6 35 C10 54 -16 56 -16 42
        C-16 33 -4 33 -4 41 C-4 46 -9 48 -13 46 C-7 55 7 48 4 35
        L-6 -7 C-11 -33 -22 -56 1 -76 C10 -67 12 -52 0 -37 C-13 -20 -36 -6 -21 12
        C-10 26 12 20 13 5 C14 -9 -4 -14 -9 0 C-11 5 -7 10 -4 12Z"/>
      <text x="-3" y="68" text-anchor="middle" font-size="16" font-weight="800">8</text></g>`;
    return svg;
  }
  function score(i,rhythm=false){
    let svg=staff();
    if(!rhythm)svg+=glyph(i,161);
    else{
      svg+=label(75,60,'4',28)+label(75,92,'4',28);
      [107,189,230,271].forEach((x,k)=>{svg+=glyph(9,x,k===0,k)});
      svg+=line(239.4,28,280.4,28,'var(--green)',6);
      ['1','2','3','4','&'].forEach((s,j)=>svg+=label([107,148,189,230,271][j],123,s,14,j===1?'var(--grey)':'var(--text)'));
    }
    const aria=rhythm?'Rhythmus anhören':loc(i)+'. Ton anhören';
    return '<button type="button" class="nr-score" data-act="play" aria-label="'+aria+'">'+svg+'</svg><small>'+(rhythm?'Takt anhören':'Ton hören')+'</small></button>';
  }
  function btn(act,txt,cl='',extra=''){
    return '<button type="button" class="'+cl+'" data-act="'+act+'" '+extra+'>'+txt+'</button>';
  }
  function tab(act,t,yes,cl=''){return btn(act,t,cl,'aria-pressed="'+yes+'"')}
  function tip(i){
    return '<div class="nr-tip"><p>'+tips[i]+'</p>'+btn('voice'+i,'Tipp hören')+'</div>';
  }
  function grip(n){return 'Saite '+n.string+' · '+(n.fret?'Bund '+n.fret:'leer')}
  function info(n){
    return 'Geschrieben '+n.name+(n.octave+1)+' · klingt als '+n.name+n.octave;
  }
  function lesson(){
    const n=notes[index];
    const k=index<6?0:index>15||index===6||index===9?3:index%2?1:2;
    const explain=index<6||index>16?'Kurze Hilfslinien verlängern das System. Zähle sie von den fünf langen Linien aus nach aussen.':
      n.fret?'Zähle die Bünde vom Sattel am Kopf aus. Drücke die Saite kurz vor dem Bundstäbchen und zupfe sie.':
      'Die Mitte des Notenkopfs zeigt die Tonhöhe. Geh mit ↑ und ↓ von Linie zu Lücke. Tippe auf die Note, um sie zu hören.';
    return '<p>'+explain+'</p>'+
      score(index)+
      '<div class="nr-caption">'+btn('prev','↓','','aria-label="Tiefer" '+(!index?'disabled':''))+
      '<div aria-live="polite"><b>'+n.name+' · '+grip(n)+'</b><span class="nr-muted">'+loc(index)+'</span></div>'+
      btn('next','↑','','aria-label="Höher" '+(index===17?'disabled':''))+'</div>'+
      '<div class="nr-line"><b>Leere Saiten</b><span>6 dick · 1 dünn</span></div>'+
      '<div class="nr-row">'+start.map((i,j)=>tab('note'+i,'EADGHe'[j]+'<small>'+(6-j)+'</small>',i===index,'nr-key')).join('')+'</div>'+
      '<p class="nr-muted">'+info(n)+'. Die Zahl gibt die Oktave an. Das deutsche H heisst auf vielen Stimmgeräten B.</p>'+tip(k);
  }
  function pickNew(){
    if(!bag.length)bag=[...pools[level]];
    const j=Math.floor(Math.random()*bag.length);
    pick=bag.splice(j,1)[0];choice='';
  }
  function round(l){
    level=l;answers=[];bag=[];pickNew();save();
  }
  function quiz(){
    if(pick<0)round(level);
    const n=notes[pick],ok=n.name===choice, won=answers.filter(Boolean).length;
    let out='<div class="nr-row nr-level">'+levels.map((l,i)=>tab('level'+i,l,i===level)).join('')+'</div>'+
      '<div class="nr-line"><b>Runde · '+answers.length+' von 5</b>Bestwert '+record[level]+' / 5</div>'+
      '<div class="nr-fit">'+Array.from({length:5},(_,i)=>'<i style="background:'+(i>=answers.length?'':answers[i]?'var(--green)':'var(--gold)')+'"></i>').join('')+'</div>';
    const letters=level===0?'DEFGH':'CDEFGAH';
    out+='<h3 class="nr-question">Wie heisst diese Note?</h3>'+score(pick)+
      '<div class="nr-row">'+[...letters].map(l=>btn('answer'+l,l,'nr-key '+(!choice?'':l===n.name?'right':choice===l?'wrong':''),choice?'disabled':'')).join('')+'</div>';
    if(!choice)return out+tip(level===0?1:level===1?(pick%2?1:2):0);
    return out+'<div role="status"><strong>'+(ok?'Richtig, '+n.name+'!':'Du hast '+choice+' gewählt. Es ist '+n.name+'.')+'</strong> '+loc(pick)+' liegt '+n.name+'.<br>'+grip(n)+' · '+info(n)+'.'+
       (answers.length===5?'<p><b>'+won+' von 5 richtig.</b> '+(won<4?'Übe nochmals in Ruhe.':level<2?'Bereit für die nächste Stufe.':'Du kannst jetzt auch Hilfslinien lesen.')+'</p>':'')+
       '</div>'+btn('advance',answers.length<5?'Nächste Note':won>=4&&level<2?'Nächste Stufe':'Neue Runde','nr-go');
  }
  function rhythm(){
    return '<p>Im 4/4-Takt zählst du vier Viertel. Bei 60 BPM dauert jeder Schlag eine Sekunde. Spiele alles auf der leeren G-Saite.</p>'+score(9,true)+
    '<p><strong>1 und 2</strong> · Der leere Kopf mit Hals ist eine halbe Note. Spiele nur auf 1 und lass den Ton über die 2 klingen.</p>'+
    '<p><strong>3</strong> · Der volle Kopf mit Hals ist eine Viertelnote. Spiele einmal.</p>'+
    '<p><strong>4 und</strong> · Der Balken verbindet zwei Achtel. Spiele zweimal im gleichen Abstand.</p>'+tip(4);
  }
  // Live-Lektion. Der Tuner liefert eine Frequenz, kein Audiosignal. Sein
  // Cent-Wert bezieht sich auf offene Saiten. Hier zählt die angezeigte Note.
  const micIcon='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3M8 22h8"/></svg>';
  const speakerIcon='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9h4l6-5v16l-6-5H4ZM18 8q4 4 0 8"/></svg>';
  const square='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="3" fill="currentColor"/></svg>';
  const sessions=[
    {title:'Leere Saiten', label:'Langsam', limit:25, sustain:240, wait:650,
      lines:[[0,3,6,9,11,14,11,9],[14,11,9,6,3,0,3,6]]},
    {title:'Kleine Melodie', label:'Melodie', limit:18, sustain:170, wait:380,
      lines:[[12,13,14,16,14,13,11,12],[9,10,11,13,12,11,10,9],[6,7,8,10,9,8,7,6]]},
    {title:'Vom Blatt', label:'Profi', limit:12, sustain:120, wait:180,
      lines:[[5,7,9,12,11,13,16,14,12,9,7,5],[0,2,4,7,9,12,11,14,13,11,7,4],[3,5,7,10,12,14,17,16,15,12,10,7]]}
  ];
  function midi(n){return [0,64,59,55,50,45,40][n.string]+n.fret}
  function toHz(m){return 440*2**((m-69)/12)}
  function hz(f){return f.toFixed(1).replace('.',',')+' Hz'}
  function toneName(m){
    return ['C','Cis','D','Dis','E','F','Fis','G','Gis','A','B','H'][m%12]+(Math.floor(m/12)-1);
  }
  function livePanel(){
    return `<section class="nr-live" aria-label="Noten mit der Gitarre spielen">
      <div class="nr-row nr-levels" role="group" aria-label="Übung wählen">
        ${sessions.map((s,j)=>tab('practice'+j,s.label,j===0)).join('')}
      </div>
      <div class="nr-title"><b class="nr-song"></b><span class="nr-count"></span></div>
      <div class="nr-fit" aria-hidden="true"></div>
      <div class="nr-page">
        <div class="nr-paper" role="group" aria-label="Notenzeile. Tippe zum Anhören auf eine Note."></div>
        <div class="nr-goal">
          <div aria-live="polite" aria-atomic="true"><b></b><small></small></div>
          ${btn('example',speakerIcon+'Vorbild','nr-hear','aria-label="Beispielton anhören"')}
        </div>
      </div>
      <div class="nr-feedback">
        <div class="nr-tone"><span class="nr-result" role="status"></span><span class="nr-value"></span></div>
        <div class="nr-scale" aria-hidden="true"><i class="nr-pin" hidden></i></div>
        <p class="nr-advice"></p>
      </div>
      ${btn('micro',micIcon+'Mikrofon einschalten','nr-mic','aria-pressed="false"')}
      <p class="nr-private">Nur lokal. Keine Aufnahme, kein Upload.</p>
      <div class="nr-btns" hidden>${btn('repeat','Wiederholen')}${btn('more','Weiter')}</div>
      <details>
        <summary>Hilfe zu Noten und Tonhöhe</summary>
        <p class="nr-position"></p>
        <p>Die kleine 8 unter dem Schlüssel bedeutet, dass die Gitarre eine Oktave tiefer klingt. Saite 6 ist die dickste. Leer heisst ohne Greifen.</p>
        <p>Die Mitte ist das Ziel. Links klingt dein Ton zu tief, rechts zu hoch. 100 Cent sind ein Halbton, auf der Gitarre also ein Bund.</p>
        <p class="nr-tolerance"></p>
        <p>Das Mikrofon erkennt die Tonhöhe, aber keine Griffposition. Dämpfe andere Saiten und spiele in einem ruhigen Raum ohne Begleitmusik.</p>
      </details>
    </section>`;
  }
  function mountLive(panel){
    const $=name=>panel.querySelector('.nr-'+name);
    const controls=panel.querySelectorAll('[data-act^=practice]');
    const micButton=$('mic'), goal=$('goal'), example=$('hear'), paper=$('paper');
    const result=$('result'), value=$('value'), pin=$('pin'), advice=$('advice');
    const tuner=window.Tuner,dialog=panel.closest('dialog');
    let stage=0, variant=0, at=0, list=[], passed=new Set(), current, finished=false;
    let mic='off', session=0, token=0, oldMidi=null, holdAt=0, lastGood=0, streak=0;
    let matched=false, until=0, anim, soundTimer, lastVoice=0, playingRef=false, disposed=false;
    let startedAt=0, lastUI=0;
    const now=()=>performance.now();
    const active=()=>!disposed&&root&&root.contains(panel);
    const profile=()=>sessions[stage];
    function put(el,text){if(el.textContent!==text)el.textContent=text}
    function tell(title,body,shade='var(--green)',reading='',cents=null){
      put(result,title);put(advice,body);put(value,reading);
      panel.style.setProperty('--quality',shade);
      pin.hidden=cents===null;
      if(!pin.hidden)pin.style.left=Math.max(0,Math.min(100,50+cents))+'%';
    }
    function clearStreak(){streak=0;lastGood=0;holdAt=0}
    function idle(){
      if(finished){
        tell('✓ Alle Töne getroffen!','Die Runde ist geschafft. Das Mikrofon ist ausgeschaltet.');
      }else if(mic==='pending'){
        tell('Warte auf Freigabe','Erlaube den Mikrofonzugriff im Browser. Du kannst die Anfrage hier abbrechen.','var(--gold)');
      }else if(mic==='on'){
        tell('Ich höre zu','Zupfe die markierte Note einzeln. Lass sie kurz klingen.');
      }else{
        tell('Spiele die grüne Note',stage===2?'Lies die Note vom Blatt. Die Griffhilfe findest du unten.':'Starte das Mikrofon. Sobald der Ton passt, geht es zur nächsten Note.');
      }
    }
    function buttonState(){
      micButton.setAttribute('aria-pressed',String(mic!=='off'));
      micButton.innerHTML=mic==='off'?micIcon+'Mikrofon einschalten':square+(mic==='pending'?'Anfrage abbrechen':'Mikrofon ausschalten');
      micButton.hidden=finished;
      $('btns').hidden=!finished;
      $('private').hidden=finished;
      example.disabled=mic==='pending'||matched;
      example.innerHTML=playingRef?square+'Stopp':speakerIcon+'Anhören';
      example.setAttribute('aria-label',playingRef?'Beispielton stoppen':'Beispielton anhören');
    }
    function show(){
      current=notes[list[at]];
      const bar=Math.floor(at/4)*4, target=midi(current), pro=stage===2&&!matched&&!finished;
      controls.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===stage)));
      put($('song'),profile().title+' · Takt '+(1+bar/4));
      put($('count'),passed.size+' / '+list.length+' richtig');
      $('fit').innerHTML=list.map((_,j)=>'<i class="'+(passed.has(j)?'done':at===j?'current':'')+'"></i>').join('');
      let svg=staff()+label(75,60,'4',28)+label(75,92,'4',28), buttons='';
      for(let j=0;j<4;j++){
        const idx=bar+j, x=110+55*j, on=idx===at, n=notes[list[idx]], done=passed.has(idx);
        const shade=on&&!matched&&!finished?'nr-picked':done?'nr-past':'nr-later';
        if(on)svg+='<rect x="'+(x-20)+'" y="5" rx="9" width="40" height="160" fill="var(--green)" opacity=".10"/>';
        svg+=glyph(n.i,x,false,null,shade);
        const hint='Note '+(idx+1)+', '+loc(n.i)+(on?', aktuell':'')+'. Anhören';
        buttons+=btn('listen'+idx,'','nr-hot','style="left:'+((x-27.5)*100/316)+'%;width:'+(55*100/316)+'%" aria-label="'+hint+'" '+(mic==='pending'||matched?'disabled':''));
      }
      paper.innerHTML=svg+'</svg>'+buttons;
      put(goal.querySelector('b'),pro?'Note '+(at+1)+' · Vom Blatt':toneName(target)+' · '+grip(current));
      put(goal.querySelector('small'),pro?'Tipp unter „Hilfe“':'Notiert '+toneName(target+12)+' · '+hz(toHz(target)));
      put($('position'),loc(current.i)+' steht '+toneName(target+12)+'. Spiele '+toneName(target)+' auf Saite '+current.string+(current.fret?' im '+current.fret+'. Bund.':' ohne zu greifen.'));
      const option=profile();
      panel.style.setProperty('--lo',50-option.limit+'%');
      panel.style.setProperty('--hi',50+option.limit+'%');
      put($('tolerance'),'Ziel für „'+option.label+'“ ist ein stabiler Ton bis ±'+option.limit+' Cent. Spiele in deinem Tempo. Nur die Tonhöhe zählt.');
      buttonState();
    }
    function silence(){
      ++token;clearTimeout(soundTimer);
      playingRef=false;window.Sound?.stop();
      until=now()+400;lastVoice=0;clearStreak();
    }
    function cancel(){
      clearTimeout(anim);matched=false;oldMidi=null;silence();
    }
    function advance(){
      if(passed.size===list.length){finished=true;return}
      do{at=(at+1)%list.length}while(passed.has(at));
    }
    function off(reason){
      // Ausschalten während der Bestätigung darf keinen Treffer löschen.
      if(matched)advance();
      ++session;
      const hadMic=mic!=='off';
      mic='off';cancel();
      if(hadMic&&tuner)tuner.stop();
      if(!active())return;
      show();idle();
      if(reason)tell('Mikrofon aus',reason,'var(--gold)');
    }
    function choose(s,v){
      if(mic==='pending')off();
      cancel();
      stage=s;variant=v;list=profile().lines[v];at=0;passed=new Set();finished=false;
      startedAt=now();show();idle();
    }
    function reference(i){
      if(matched||mic==='pending')return;
      const was=playingRef&&at===i;
      cancel();
      if(i!==at){at=i;show()}
      if(was){buttonState();idle();return}
      const id=token;
      playingRef=true;until=Infinity;buttonState();
      tell('Beispielton',mic==='on'?'Hör zu. Die Tonerkennung pausiert während des Beispiels.':'Hör dir den Ton an. Zupfe ihn danach auf deiner Gitarre.','var(--tap)');
      const release=error=>{
        if(!active()||id!==token)return;
        silence();buttonState();idle();startedAt=now();
        if(error)tell('Kein Beispielton','Prüfe die Lautstärke und tippe nochmals auf „Anhören“.','var(--gold)');
      };
      // Auch beim Abbruch die ausklingende Referenz nicht als Antwort werten.
      try{
        Promise.resolve(Sound.tone('n'+current.string,current.fret)).then(ok=>{
          if(id!==token||!active())return;
          if(ok===false)return release(false);
          soundTimer=setTimeout(()=>release(false),1150);
        },()=>release(true));
      }catch{release(true)}
    }
    function next(){
      if(!active()||!matched||mic!=='on')return;
      matched=false;oldMidi=midi(current);advance();
      if(finished){off();return}
      if(midi(notes[list[at]])===oldMidi)oldMidi=null;
      lastVoice=0;startedAt=now();clearStreak();
      show();idle();
    }
    function coach(diff){
      const high=diff>0, distance=Math.abs(diff), s=current.string, b=current.fret;
      if(distance<55){
        if(!b)return 'Prüfe zuerst Saite '+s+'. Falls sie verstimmt ist, stimme sie vorsichtig etwas '+(high?'tiefer.':'höher.');
        return high?'Greife mit weniger Druck, ohne die Saite seitlich zu ziehen. Prüfe die leere Saite.':
          'Greife kurz vor dem Bundstäbchen. Prüfe auch die Stimmung der leeren Saite.';
      }
      const frets=Math.round(distance/100);
      if(frets%12===0)return 'Gleicher Tonname, andere Oktave. '+grip(current)+'. Saite 6 ist die dickste.';
      if(b&&frets<=3&&(!high?b>=frets:true)){
        return 'Auf Saite '+s+' gehst du '+(frets===1?'einen Bund':frets+' Bünde')+' Richtung '+(high?'Kopf':'Korpus')+'. Ziel ist Bund '+b+'.';
      }
      return 'Prüfe Saite '+s+(b?' und Bund '+b:'. Spiele sie leer')+'. Dämpfe die anderen Saiten.';
    }
    function pitch(p){
      if(mic!=='on'||matched||finished||playingRef)return;
      const time=now();
      if(time<until)return;
      if(!p||!Number.isFinite(p.hz)||p.hz<=0){
        clearStreak();
        if(lastVoice&&time-lastVoice>240)oldMidi=null;
        if(lastVoice&&time-lastVoice>1750){lastVoice=0;idle()}
        if(!lastVoice&&time-startedAt>4500)tell('Noch kein klarer Ton','Zupfe eine Saite in der Nähe des Mikrofons. Dämpfe die anderen Saiten.','var(--gold)');
        return;
      }
      const played=69+12*Math.log2(p.hz/440),target=midi(current);
      if(oldMidi!==null&&Math.abs(played-oldMidi)<.5&&time-startedAt<1100)return;
      oldMidi=null;lastVoice=time;
      const diff=100*(played-target),good=Math.abs(diff)<=profile().limit;
      const d=Math.round(diff),reading=toneName(Math.round(played))+' · '+(d>0?'+':'')+d+' Cent';
      if(!good){
        clearStreak();
        if(time-lastUI>=75){
          lastUI=time;
          tell(diff>0?'Zu hoch ↓':'Zu tief ↑',coach(diff),Math.abs(diff)<55?'var(--gold)':'#ffad98',reading,diff);
        }
        return;
      }
      if(time-lastGood>130)clearStreak();
      if(!streak++)holdAt=time;
      lastGood=time;
      if(time-holdAt<profile().sustain||streak<4){
        tell('Passt','Lass den Ton noch kurz klingen.','var(--green)',reading,diff);
        return;
      }
      matched=true;passed.add(at);show();
      tell('✓ Getroffen!',info(current)+'.','var(--green)',reading,diff);
      anim=setTimeout(next,profile().wait);
    }
    function toggle(){
      if(mic!=='off'){off();return}
      if(finished)return;
      if(!tuner){off('Die Tonerkennung ist nicht verfügbar. Lade die Seite neu.');return}
      cancel();mic='pending';show();idle();
      const id=++session;
      const valid=()=>active()&&id===session;
      const failed=message=>{if(valid())off(message||'Bitte prüfe den Mikrofonzugriff im Browser.')};
      try{
        Promise.resolve(tuner.start(p=>{if(valid())pitch(p)},failed)).then(ok=>{
          if(!valid())return;
          if(!ok){failed();return}
          mic='on';startedAt=now();show();idle();
        },()=>failed());
      }catch{failed()}
    }
    function act(a){
      if(!active())return;
      if(a==='micro')toggle();
      else if(a==='example')reference(at);
      else if(a.startsWith('listen'))reference(+a.slice(6));
      else if(a.startsWith('practice')&&+a.slice(8)!==stage)choose(+a.slice(8),0);
      else if(a==='repeat')choose(stage,variant);
      else if(a==='more')choose(stage,(variant+1)%profile().lines.length);
    }
    function hide(e){
      if(e.type==='pagehide'||document.hidden){
        if(mic!=='off')off('Beim Verlassen der Seite ausgeschaltet. Zum Fortsetzen erneut starten.');
        else if(playingRef){silence();buttonState();idle()}
      }
    }
    const closed=()=>{if(active())close()};
    dialog?.addEventListener('close',closed);
    document.addEventListener('visibilitychange',hide);
    window.addEventListener('pagehide',hide);
    choose(0,0);
    return {act,dispose(){
      disposed=true;off();
      dialog?.removeEventListener('close',closed);
      document.removeEventListener('visibilitychange',hide);
      window.removeEventListener('pagehide',hide);
    }};
  }
  let liveSession=null;
  function render(focus){
    liveSession?.dispose();liveSession=null;
    root.innerHTML=css+'<div class="nr"><div class="nr-row nr-tabs">'+tab('live',micIcon+'Mitspielen',mode==='live')+tab('learn','Lernen',mode==='learn')+tab('quiz','Quiz',mode==='quiz')+tab('beat','Takt',mode==='beat')+'</div>'+
      (mode==='live'?livePanel():mode==='learn'?lesson():mode==='quiz'?quiz():rhythm())+'<div hidden class="nr-error" role="alert"></div></div>';
    if(mode==='live')liveSession=mountLive(root.querySelector('.nr-live'));
    if(focus)root.querySelector('[data-act="'+focus+'"]')?.focus({preventScroll:true});
  }
  function beat(){
    const was=playing;stop();
    const text=root.querySelector('.nr-score small');
    const light=root.querySelectorAll('[data-beat]');
    const reset=()=>{text.textContent='Takt anhören';light.forEach(l=>l.classList.remove('nr-hit'));playing=false};
    if(was)return reset();
    playing=true;text.textContent='Stopp';
    const id=serial,t=performance.now();
    function step(i){
      if(id!==serial)return;
      Sound.stop();
      if(i===4)return reset();
      light.forEach((l,j)=>l.classList.toggle('nr-hit',i===j));
      audio(id,()=>Sound.tone('n3',0));
      timer=setTimeout(()=>step(i+1),Math.max(0,t+[2000,3000,3500,4000][i]-performance.now()));
    }
    step(0);
  }
  function click(e){
    const a=e.target.closest('button[data-act]')?.dataset.act;
    if(!a||a===mode)return;
    if(mode==='live'&&!['learn','quiz','beat'].includes(a))return liveSession?.act(a);
    if(a==='play')return mode==='beat'?beat():tone(notes[mode==='learn'?index:pick]);
    if(a.startsWith('voice')){
      stop();render(a);audio(serial,()=>Sound.voice(68+Number(a.slice(5))));return;
    }
    stop();
    let focus=a;
    if(['live','learn','beat','quiz'].includes(a))mode=a;
    else if(a==='prev'||a==='next'||a.startsWith('note')){
      index=a==='prev'?Math.max(index-1,0):a==='next'?Math.min(index+1,17):Number(a.slice(4));
      save();tone(notes[index]);
    }else if(a.startsWith('level')){
      const l=Number(a.slice(5));if(l!==level)round(l);
    }else if(a.startsWith('answer')&&!choice){
      choice=a.slice(6);answers.push(choice===notes[pick].name);
      record[level]=Math.max(record[level],answers.filter(Boolean).length);
      save();tone(notes[pick]);focus='advance';
    }else if(a==='advance'&&choice){
      if(answers.length===5)round(answers.filter(Boolean).length>=4?Math.min(level+1,2):level);
      else pickNew();
      focus='play';
    }
    render(focus);
  }
  function close(){
    if(!root)return;
    liveSession?.dispose();liveSession=null;
    stop();root.removeEventListener('click',click);root=null;
  }
  function open(container,initial='live'){
    close();root=container;load();mode=['learn','quiz','beat'].includes(initial)?initial:'live';
    root.addEventListener('click',click);render();
  }
  window.Noten=Object.freeze({open,close});
})();
