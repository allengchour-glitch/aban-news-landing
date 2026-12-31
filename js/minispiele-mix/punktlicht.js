// Punkte aus dem sichtbaren Spiel lesen. Kein Zugriff auf die Eingabe oder das Netzwerk.
(() => {
  const spiele = {
    'auto-rennen': ['scoreRed','scoreBlue','spur','#ffd166'],
    'ballon-pump': ['score0','score1','blase','#ff93cf'],
    'drei-gewinnt': ['scoreX','scoreO','kreuz','#51e9df'],
    elfmeter: ['score1','score2','ball','#9cff88'],
    'farb-klick': ['pUnten','pOben','stern','#ffa548'],
    'hoch-tief': ['pts1','pts2','karte','#ffc965'],
    'mathe-duell': ['score1','score2','plus','#58e3ff'],
    maulwurf: ['s1','s2','erde','#ffb977'],
    memory: ['s1','s2','karte','#ff9fe1'],
    pong: ['ptsP1','ptsP2','ball','#7cefff'],
    'punkte-jagd': ['s1','s2','stern','#ffe467'],
    'quiz-buzzer': ['pt1','pt2','blitz','#ffad40'],
    'reaktions-duell': ['s1','s2','blitz','#64ffa0'],
    'schere-stein-papier': ['s1','s2','papier','#ffa6cf'],
    'schlange-duell': ['scoreBlue','scorePink','block','#83ff9b'],
    simon: ['best1','best2','blase','#a4e0ff'],
    'stapel-turm': ['v1','v2','block','#ffc268'],
    'tap-duell': ['cntBottom','cntTop','spur','#ffbe73'],
    tauziehen: ['s1','s2','erde','#ffce84'],
    'vier-gewinnt': ['scoreR','scoreY','ball','#ffdf4d']
  };
  const key = location.pathname.split('/').pop().replace(/\.html$/, '');
  const spiel = spiele[key];
  if (!spiel || !Element.prototype.animate) return;
  const [, ,motiv,farbe] = spiel;
  const ruhig = matchMedia('(prefers-reduced-motion: reduce)');
  // In der Mitte liegt die Spielfläche, bei Vier gewinnt sogar die letzte Spalte.
  const css=document.createElement("style");
  css.textContent=`
    #arcadeChat.spielchat{top:calc(6px + env(safe-area-inset-top,0px))!important;right:8px!important}
    body>footer{background:#fffdf6ed;color:#183453;border-radius:16px;opacity:1!important;padding:8px!important}
    body>footer a{color:#183453!important;display:inline-flex;min-height:30px;align-items:center}
    button:focus-visible{outline:3px solid #fff;box-shadow:0 0 0 6px #143e66}
    @media(prefers-reduced-motion:no-preference){
      :is(#ovStart,#startScreen,#startOv,#startOverlay,#startO,#start)>.card{animation:auftritt .38s cubic-bezier(.22,.82,.34,1.16)}
      @keyframes auftritt{from{opacity:0;transform:translateY(12px) scale(.96)}}
    }`;
  document.head.append(css);
  const serien={
    'auto-rennen':'Turbo','ballon-pump':'Druckprofi','drei-gewinnt':'Taktik',elfmeter:'Torriecher',
    'farb-klick':'Farbrausch','hoch-tief':'Glücksgriff','mathe-duell':'Rechenlauf',maulwurf:'Volltreffer',
    memory:'Paarserie',pong:'Ballserie','punkte-jagd':'Zielserie','quiz-buzzer':'Wissenslauf',
    'reaktions-duell':'Blitzstart','schere-stein-papier':'Lesekunst','schlange-duell':'Futterserie',
    simon:'Klangfolge','stapel-turm':'Hochbau','tap-duell':'Im Takt',tauziehen:'Zugkraft','vier-gewinnt':'Vierer-Serie'
  };
  let letzter="",serie=0;
  function bonus(el,id){
    serie=letzter===id?serie+1:1;letzter=id;
    if(serie!==3&&serie!==5&&serie%10!==0)return;
    const r=el.getBoundingClientRect();
    if(!r.width||!r.height)return;
    const label=document.createElement('div');
    label.textContent=serien[key]+" ×"+serie;
    label.style.cssText="position:fixed;pointer-events:none;z-index:200000;white-space:nowrap;color:#fff;background:#102943;border-radius:30px;border:2px solid "+farbe+";padding:4px 10px;font:800 13px system-ui;left:"+Math.max(8,Math.min(innerWidth-162,r.x-65))+"px;top:"+Math.max(6,r.top>48?r.top-35:r.bottom+4)+"px";
    document.body.append(label);
    label.animate([{opacity:0,transform:"scale(.8)"},{opacity:1,offset:.12,transform:"none"},{opacity:1,offset:.78},{opacity:0}],{duration:1000}).finished.then(()=>label.remove(),()=>label.remove());
  }
  const formen = {stern:'✦',blitz:'ϟ',plus:'+',kreuz:'×',blase:'○',ball:'●',block:'▪',karte:'▰',papier:'▱',erde:'•',spur:'╱'};
  function funkeln(el) {
    const r = el.getBoundingClientRect();
    if (!r.width || !r.height || r.bottom<0 || r.top>innerHeight) return;
    const x=r.left+r.width/2, y=r.top+r.height/2;
    const richtung=y<innerHeight/2 ? 1 : -1;
    const feld=document.createElement('div');
    feld.setAttribute('aria-hidden','true');
    feld.style.cssText='position:fixed;pointer-events:none;z-index:20;width:0;height:0;left:'+x+'px;top:'+y+'px';
    document.body.append(feld);
    const lauf=[];
    for(let i=0;i<6;i++){
      const teil=document.createElement('i');
      teil.textContent=formen[motiv];
      teil.style.cssText='position:absolute;pointer-events:none;font:900 15px/1 system-ui;left:-7px;top:-7px;color:'+(i%3?farbe:'#fff')+';text-shadow:0 0 5px '+farbe+',0 1px 2px #182235';
      feld.append(teil);
      const winkel=(i-2.5)*.56, dx=Math.sin(winkel),dy=richtung*Math.cos(winkel);
      const schritt=(d,fall,a)=>'translate('+dx*d+'px,'+(dy*d+fall)+'px) rotate('+a+'deg)';
      lauf.push(teil.animate([
        {transform:schritt(10,0,0),opacity:0},
        {transform:schritt(23,0,i*8),opacity:1,offset:.24},
        {transform:schritt(40+i%2*14,10,i*28),opacity:0}
      ],{duration:390+i*16,easing:'ease-out',fill:'both'}).finished);
    }
    Promise.allSettled(lauf).then(()=>feld.remove());
  }
  for(const id of spiel.slice(0,2)){
    const el=document.getElementById(id);
    if(!el)continue;
    const zahl=()=>Number(el.textContent.match(/\d+/)?.[0]||0);
    let alt=zahl(),ab=0;
    new MutationObserver(()=>{
      const n=zahl(),mehr=n>alt;
      if(n<alt){serie=0;letzter=""}
      alt=n;
      if(!mehr||document.hidden||performance.now()<ab)return;
      ab=performance.now()+420;
      el.animate([{textShadow:'0 0 8px '+farbe},{}],{duration:300});
      if(!ruhig.matches){funkeln(el);bonus(el,id)}
    }).observe(el,{subtree:true,childList:true,characterData:true});
  }
})();
