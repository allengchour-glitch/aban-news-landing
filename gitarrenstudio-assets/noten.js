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
  </style>`;
  const start=[0,3,6,9,11,14];
  const pools=[[7,9,11,13,15],[7,8,9,10,11,12,13,14,15],[0,1,2,3,4,5,6,16,17]];
  const levels=['Linien','Gemischt','Hilfslinien'];
  const key='guitarpercussion.noten.1';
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
  function glyph(i,x,open=false,beat=null){
    const y=96-8*(i-7),up=i<11,dir=up?-1:1;
    let out='';
    for(let d=3;d<=Math.abs(i-11)/2;d++)
      {const ly=64+(i<11?1:-1)*16*d;out+=line(x-17,ly,x+17,ly,'#e2e9e4',1.65);}
    return out+'<g '+(beat===null?'':'data-beat="'+beat+'"')+' fill="var(--green)"><ellipse rx="10.5" ry="7.15" transform="translate('+x+' '+y+') rotate(-21)"/>'+
      (open?'<ellipse rx="8.6" ry="3.45" transform="translate('+x+' '+y+') rotate(-32)" fill="#0f1412"/>':'')+
      '<rect x="'+(x-dir*9.4-1.1)+'" y="'+(up?y-55:y)+'" width="2.2" height="55"/></g>';
  }
  function score(i,rhythm=false){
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
  function render(focus){
    root.innerHTML=css+'<div class="nr"><div class="nr-row nr-tabs">'+tab('learn','Entdecken',mode==='learn')+tab('quiz','Quiz',mode==='quiz')+tab('beat','Rhythmus',mode==='beat')+'</div>'+
      (mode==='learn'?lesson():mode==='quiz'?quiz():rhythm())+'<div hidden class="nr-error" role="alert"></div></div>';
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
    if(!a)return;
    if(a==='play')return mode==='beat'?beat():tone(notes[mode==='learn'?index:pick]);
    if(a.startsWith('voice')){
      stop();render(a);audio(serial,()=>Sound.voice(68+Number(a.slice(5))));return;
    }
    stop();
    let focus=a;
    if(['learn','beat','quiz'].includes(a))mode=a;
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
    stop();root.removeEventListener('click',click);root=null;
  }
  function open(container){
    close();root=container;load();mode='learn';
    root.addEventListener('click',click);render();
  }
  window.Noten=Object.freeze({open,close});
})();
