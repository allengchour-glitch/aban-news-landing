// Persönliche Tagesziele. Kein Einfluss auf Uhr, Spielstand oder Netzprotokoll.
(() => {
  "use strict";
  const ziele = {};
  function ziel(id,name,aufgabe,stufen,farbe,zeichen,modus="summe",felder=""){
    ziele[id]={id,name,aufgabe,stufen,farbe:"#"+farbe,zeichen,modus,felder};
  }
  ziel("kritzelblitz","Kritzelblitz","Begriffe erraten",[1,4,10],"ff92c9","M3 21l1-5L17 3l4 4L8 20z M14 6l4 4M3 21h18");
  ziel("versteck","Versteck dich 3D","Münzen einsammeln",[3,10,24],"58f1bf","M2 12Q12 -3 22 12Q12 27 2 12Z M16 12a4 4 0 1 0-8 0a4 4 0 1 0 8 0");
  ziel("minigolf","Alpengolf","Einlochen · Par · unter Par",[1,2,3],"baff61","M8 18V2l12 5-12 4M5 15q-8 6 7 6t7-6","best");
  ziel("nexus-wacht","Nexus-Wacht","Gegner selbst besiegen",[5,30,100],"ff795a","M12 2l9 4v6q0 6-9 10Q3 18 3 12V6Z M7 11l4 4 6-7");
  ziel("menschheit","Menschheit","Neue Inseltage erleben",[1,5,15],"ffc679","M12 2C14 9 7 9 6 5Q-3 22 12 22T18 8l-2 5z M12 14l-3 6m3-6 3 6");
  ziel("prisma-rallye","Prisma Rallye","Farbtore richtig passieren",[2,8,20],"78cfff","M4 22V3h16l-3 5 3 5H4M9 4v8M14 4v8M4 8h13");
  ziel("tempel-kampagne","Tempel der Zwei","Splitter finden",[1,3,9],"ffd15c","M12 1l8 9-8 13-8-13z M4 10h16M12 1v22");
  ziel("rift-rush","Rift Rush","Beste Kombo im Kampf",[2,5,10],"ff6594","M3 2l5 1 11 13-3 3L3 7ZM13 21l8-8M17 17l5 5M15 6l6-4-1 6-4 4M2 22l7-7","best");
  ziel("lebenspfad","Lebenspfad","Fotos ins Album aufnehmen",[1,4,9],"ff9fbd","M2 7h5l2-3h6l2 3h5v13H2z M16 13a4 4 0 1 0-8 0a4 4 0 1 0 8 0");
  ziel("neon-flug","Aether Run","Längste Flugkette",[3,10,25],"64e6ff","M12 2l10 18-10-5-10 5z M12 3v12M9 20v2m6-2v2","best");
  ziel("traumhaus","Traumhaus","Etappen der Stadtaufträge",[1,3,8],"8ce1ca","M2 11L12 2l10 9M5 9v12h14V9M10 21v-8h4v8");
  ziel("wort-des-tages","Wort des Tages","Lösen · in 4 · in 3 Versuchen",[1,2,3],"8ceb94","M3 3h18v18H3z M7 16l5-9 5 9M9 13h6","best");
  ziel("wortbruecke","Wortbrücke","Lösen · ohne Hilfe · direkt ohne Hilfe",[1,2,3],"83c3ff","M2 19v-6Q12 1 22 13v6M2 14h20M7 10v9m10-9v9");
  ziel("neon-park","Neon-Park","Premieren in einem Park",[1,2,4],"ffac54","M21 10a9 9 0 1 0-18 0a9 9 0 1 0 18 0M6 22l6-12 6 12M4 6l16 8M4 14l16-8M12 2v8","best");
  ziel("neon-wildnis","Neon Wildnis","Bäume fällen",[2,7,18],"afe775","M12 2l7 9h-3l6 7H2l6-7H5z M12 18v4");
  ziel("neon-dungeon","Neon Dungeon","Kristalle bergen",[1,5,12],"c398ff","M12 22L3 18 2 8l6 4 4-10 4 10 6-4-1 10z M8 12l4 10 4-10");
  ziel("neon-zusammen","Tempel Klassiker","Gemeinsam Edelsteine finden",[1,4,8],"69e7ff","M9 16L2 9l7-7 7 7z M15 22l-7-7 7-7 7 7z");
  ziel("neon-survivor","Neon Survivor","Gegner besiegen",[12,60,180],"ff6559","M12 2l9 4v6l-9 10-9-10V6z M7 11h10M12 6v10");
  ziel("neon-racer","Neon Racer","Resonanzen in einem Lauf",[3,9,16],"fc83a2","M3 20l3-12h12l3 12M6 15h3m6 0h3M12 3v3","best");
  ziel("neon-jump","Jump Klassiker","Ziel · ohne Sturz · alle Münzen",[1,2,3],"71def8","M3 20h6v-5h6v-5h6M4 11l7-7H6m5 0v5","best");
  ziel("neon-jump-kampagne","Neon Jump","Kampagnenlevel abschließen",[1,3,7],"ffcf73","M6 22V3l13 4-13 5M3 22h9");
  // Im lokalen Duell zählt die gemeinsame Leistung beider Seiten.
  function mini(id,name,einheit,stufen,farbe,zeichen,felder,modus){
    ziel("minispiele/"+id,name,einheit,stufen,farbe,zeichen,modus,felder);
  }
  mini("auto-rennen","Auto-Rennen","Gänge hochschalten",[2,6,14],"ff9545","M4 4v16M12 4v16M20 4v8H4","scoreRed scoreBlue");
  mini("ballon-pump","Ballon-Pump","Ballonpunkte",[1,3,7],"ffa5d5","M12 17C1 13 4 2 12 2s11 11 0 15l2 2h-4zM12 19l-1 3","score0 score1");
  mini("drei-gewinnt","Drei gewinnt","Entschiedene Partien",[1,3,6],"85efde","M8 2v20M16 2v20M2 8h20M2 16h20M10 10l4 4m0-4-4 4","scoreX scoreO");
  mini("elfmeter","Elfmeter","Tore schießen",[1,5,12],"9afe94","M2 20V5h20v15M6 6v8M18 6v8M2 10h20M16 17a4 4 0 1 0-8 0a4 4 0 1 0 8 0","score1 score2");
  mini("farb-klick","Farb-Klick","Farbpunkte",[2,6,15],"ff8bc0","M12 2Q-4 21 12 22T12 2M7 15l3 3","pUnten pOben");
  mini("hoch-tief","Hoch oder tief","Richtige Tipps",[2,7,15],"ffc678","M6 20V4L2 9m4-5 4 5M18 4v16l4-5m-4 5-4-5","pts1 pts2");
  mini("mathe-duell","Mathe-Duell","Rechenpunkte",[2,7,20],"5fdfff","M3 7h8M7 3v8M14 7h7M4 15l6 6m0-6-6 6M14 16h7m-7 4h7","score1 score2");
  mini("maulwurf","Maulwurf","Treffer",[4,14,35],"ffb877","M2 20h20M5 20V12a7 7 0 1 1 14 0v8M9 12h.1M15 12h.1M10 15l2 2 2-2","s1 s2");
  mini("memory","Memory","Paare aufdecken",[2,6,12],"f69bff","M2 3h9v15H2zM14 6h8v15h-8zM5 10h3m8 3h4","s1 s2");
  mini("pong","Pong","Bälle verwandeln",[2,5,12],"76e8ff","M3 4v10m18-4v10M9 4l9 11-9 6M11 13a3 3 0 1 0-6 0a3 3 0 1 0 6 0","ptsP1 ptsP2");
  mini("punkte-jagd","Punkte-Jagd","Ziele treffen",[3,14,35],"ffe864","M12 1v6m0 10v6M1 12h6m10 0h6M20 12a8 8 0 1 0-16 0a8 8 0 1 0 16 0","s1 s2");
  mini("quiz-buzzer","Quiz-Buzzer","Wissenspunkte",[1,4,10],"ffb360","M5 16v-4a7 7 0 1 1 14 0v4M2 16h20v4H2zM12 2v3","pt1 pt2");
  mini("reaktions-duell","Reaktionsduell","Reaktionspunkte",[1,4,10],"79ffb5","M14 2L4 14h7l-1 8 10-13h-7z","s1 s2");
  mini("schere-stein-papier","Schere Stein Papier","Gewonnene Würfe",[1,4,9],"ffa1dc","M9 18a3 3 0 1 0-6 0a3 3 0 1 0 6 0L20 3M15 18a3 3 0 1 1 6 0a3 3 0 1 1-6 0L4 3","s1 s2");
  mini("schlange-duell","Schlangen-Duell","Futter sammeln",[2,8,18],"a8ff83","M2 20h14v-5H6V9h14V4H9M19 5h-1","scoreBlue scorePink");
  mini("simon","Simon","Längste Tonfolge",[2,5,9],"cfa6ff","M9 17V5l11-3v12M9 17a3 3 0 1 0-6 0a3 3 0 1 0 6 0M20 14a3 3 0 1 0-6 0a3 3 0 1 0 6 0","best1 best2","best");
  mini("stapel-turm","Stapel-Turm","Blöcke stapeln",[2,6,15],"ffcb79","M2 21h20v-5H2zM4 16v-5h15v5M7 11V6h12v5M3 2h10","v1 v2");
  mini("tap-duell","Tap-Duell","Rhythmuspunkte",[200,800,1800],"ffb579","M2 12h5l3-9 4 18 3-9h5","cntBottom cntTop");
  mini("tauziehen","Tauziehen","Seilduelle gewinnen",[1,3,7],"ffe19a","M2 12h20M6 8l-4 4 4 4M18 8l4 4-4 4M12 4v16","s1 s2");
  mini("vier-gewinnt","Vier gewinnt","Viererreihen bilden",[1,2,5],"ffdc4f","M2 4h20v16H2z M6 8v.2M10 11v.2M14 14v.2M18 17v.2","scoreR scoreY");

  const seite=location.pathname.replace(/^\//,"").replace(/\.html$/,"");
  // Das Archivspiel hat keine Route im Katalog.
  if(seite==="neon-realm")ziel("neon-realm","Neon Realm","Stufen aufsteigen",[1,3,6],"bc99ff","M12 2L3 9L6 19L12 22L18 19L21 9ZM12 2V22L3 9H21L12 22");
  const spiel=ziele[seite], liste=Object.values(ziele);
  if(!spiel && seite!=="spiele") return;
  const ruhig=matchMedia("(prefers-reduced-motion: reduce)");
  function lesen(k){
    try {return JSON.parse(localStorage.getItem(k));} catch {return null;}
  }
  function tag(){
    const d=new Date();
    return [d.getFullYear(),d.getMonth()+1,d.getDate()].join("-");
  }
  function schluessel(z){
    return "abanSterne.1."+String(lesen("abanProfile")?.aktiv||"gast")+"."+z.id;
  }
  const titel={
    "neon-realm":"Runenmeister",
    "kritzelblitz":"Pinselblitz",
    "versteck":"Schattenläufer",
    "minigolf":"Birdie-Profi",
    "nexus-wacht":"Schildwache",
    "menschheit":"Zeitreisender",
    "prisma-rallye":"Prismapilot",
    "tempel-kampagne":"Splitterhüter",
    "rift-rush":"Kombokönig",
    "lebenspfad":"Chronist",
    "neon-flug":"Sternenjäger",
    "traumhaus":"Baumeister",
    "wort-des-tages":"Wortorakel",
    "wortbruecke":"Brückenbauer",
    "neon-park":"Premierenstar",
    "neon-wildnis":"Waldläufer",
    "neon-dungeon":"Kristallsucher",
    "neon-zusammen":"Tempelfreund",
    "neon-survivor":"Schwarmbrecher",
    "neon-racer":"Asphaltlegende",
    "neon-jump":"Münzsammler",
    "neon-jump-kampagne":"Gipfelstürmer",
    "minispiele/auto-rennen":"Schaltprofi",
    "minispiele/ballon-pump":"Luftakrobat",
    "minispiele/drei-gewinnt":"Dreier-Ass",
    "minispiele/elfmeter":"Elferheld",
    "minispiele/farb-klick":"Farbmagier",
    "minispiele/hoch-tief":"Glückspilz",
    "minispiele/mathe-duell":"Rechengenie",
    "minispiele/maulwurf":"Maulwurfschreck",
    "minispiele/memory":"Merkmeister",
    "minispiele/pong":"Ballzauberer",
    "minispiele/punkte-jagd":"Zieljäger",
    "minispiele/quiz-buzzer":"Quiz-Champion",
    "minispiele/reaktions-duell":"Blitzstarter",
    "minispiele/schere-stein-papier":"Scherenprofi",
    "minispiele/schlange-duell":"Schlangenkönig",
    "minispiele/simon":"Klanggedächtnis",
    "minispiele/stapel-turm":"Hochstapler",
    "minispiele/tap-duell":"Taktgeber",
    "minispiele/tauziehen":"Seilheld",
    "minispiele/vier-gewinnt":"Reihenkünstler",
  };
  const ersatz=new Map();
  function karriere(z){
    const k=schluessel(z), w=ersatz.get(k)||lesen(k);
    return Number.isSafeInteger(w?.gesamt)&&w.gesamt>=0?w.gesamt:0;
  }
  function sammlung(){
    let xp=0;
    const trophaeen=[];
    for(const z of liste){
      const n=karriere(z);
      xp+=n;
      if(n>=3)trophaeen.push(titel[z.id]);
    }
    return {xp,level:Math.min(100,1+Math.floor(xp/5)),trophaeen};
  }
  function stand(z){
    const k=schluessel(z), w=ersatz.get(k)||lesen(k);
    return w?.tag===tag()&&Number.isSafeInteger(w.n)&&w.n>=0?w.n:0;
  }
  const rang=(z,n)=>z.stufen.filter(s=>s<=n).length;
  function beschreibung(z,n){
    const r=rang(z,n);
    return z.aufgabe+(r===3?" · Gold":z.stufen[2]===3&&z.modus==="best"?"":" · "+n+" / "+z.stufen[r]);
  }
  function abzeichen(z,r){
    const farbe=["#55627d","#ef9e70","#c7ebff","#ffce53"][r];
    return '<svg width="46" height="50" viewBox="0 0 48 52" aria-hidden="true" fill="none" stroke-linejoin="round" stroke-linecap="round">'+
      '<path d="M10 31L6 50l10-4 7 5 2-16 4 16 6-5 8 3-5-18" fill="'+farbe+'"/>'+
      '<path d="M24 2L44 12V31L24 43 4 31V12Z" fill="#0c1327" stroke="'+farbe+'" stroke-width="2.5"/>'+
      '<path d="M7 14L24 5 41 14 24 30Z" fill="'+z.farbe+'" opacity=".12"/>'+
      '<path transform="translate(12 10)" d="'+z.zeichen+'" stroke="'+z.farbe+'" stroke-width="2.2"/></svg>';
  }
  const sterne=r=>"★".repeat(r)+"☆".repeat(3-r);
  let popup,spurlos=0;
  function feier(z,n,r){
    if(document.hidden||!document.body)return;
    if(!popup){
      popup=document.createElement("div");
      popup.style.cssText="position:fixed;inset:auto 0 17% 0;margin:auto;z-index:2147483100;pointer-events:none;width:fit-content;max-width:88vw";
      popup.attachShadow({mode:"open"});
    }
    const w=popup.shadowRoot;
    w.innerHTML='<style>div{display:flex;align-items:center;gap:9px;padding:5px 16px 5px 8px;color:#fff;border-radius:17px;border:1px solid '+z.farbe+'80;background:linear-gradient(110deg,'+z.farbe+'30,transparent 48%),#0b1025f5;box-shadow:0 6px 20px #0006;font:700 14px/1.4 system-ui;text-align:left}small{font:600 12px/1.4 system-ui;color:#e2eaff}svg{flex:none}b{color:#ffdc72}</style><div role="status">'+abzeichen(z,r)+'<span><b>'+sterne(r)+'</b> '+["","Bronze","Silber","Gold"][r]+'<br><small>'+beschreibung(z,n)+'</small></span></div>';
    (document.fullscreenElement||document.body).append(popup);
    clearTimeout(spurlos);
    spurlos=setTimeout(()=>popup.remove(),2050);
    if(ruhig.matches||!popup.animate)return;
    popup.getAnimations?.().forEach(a=>a.cancel());
    popup.animate([{opacity:0,transform:"translateY(12px)"},{opacity:1,transform:"none",offset:.11},{opacity:1,offset:.84},{opacity:0,transform:"translateY(-9px)"}],{duration:2000,fill:"forwards"});
    w.querySelector("svg").animate([{transform:"rotate(-25deg) scale(.4)"},{transform:"rotate(8deg) scale(1.15)",offset:.65},{transform:"none"}],{duration:450});
    for(let i=0;i<10;i++){
      const p=document.createElement("i"), a=i*Math.PI*.2;
      p.style.cssText="position:absolute;left:28px;top:27px;width:5px;height:8px;background:"+(i%2?z.farbe:"#ffdc72")+";border-radius:60% 0";
      w.append(p);
      p.animate([{opacity:0},{opacity:1,offset:.18},{opacity:0,transform:"translate("+Math.cos(a)*65+"px,"+(Math.sin(a)*54+15)+"px) rotate(220deg)"}],{duration:670,fill:"both"});
    }
  }
  let spur=0;
  function punkte(wert=1){
    if(!spiel||!Number.isSafeInteger(wert)||wert<=0)return;
    window.Meisterspur?.punkt(spiel,"meister."+schluessel(spiel),wert);
    const alt=stand(spiel), n=Math.min(spiel.stufen[2],spiel.modus==="best"?Math.max(alt,wert):alt+wert);
    if(n<=alt)return;
    const k=schluessel(spiel), daten={tag:tag(),n,gesamt:karriere(spiel)+rang(spiel,n)-rang(spiel,alt)};
    try {localStorage.setItem(k,JSON.stringify(daten));ersatz.delete(k);}catch{ersatz.set(k,daten);}
    const r=rang(spiel,n);
    if(r>rang(spiel,alt)){
      spur=performance.now();
      feier(spiel,n,r);
    }
  }
  if(spiel){
    window.Sternpass={
      punkt:punkte,sammlung,
      abbruch:()=>window.Meisterspur?.punkt(spiel,"meister."+schluessel(spiel),0),
      karte:el=>window.Meisterspur?.karte(el,spiel,"meister."+schluessel(spiel)),
      impuls:()=>ruhig.matches||!spur?0:Math.max(0,1-(performance.now()-spur)/1250),
      text:()=>sterne(rang(spiel,stand(spiel)))+"  "+beschreibung(spiel,stand(spiel))
    };
    if(spiel.felder)for(const id of spiel.felder.split(" ")){
      const el=document.getElementById(id);
      if(!el)continue;
      function lies(){return Number(el.textContent.match(/-?\d+/)?.[0]||0);}
      let vorher=lies();
      new MutationObserver(()=>{
        const jetzt=lies();
        if(jetzt>vorher)punkte(spiel.modus==="best"?jetzt:jetzt-vorher);
        vorher=jetzt;
      }).observe(el,{characterData:true,childList:true,subtree:true});
    }
    return;
  }
  const platz=document.getElementById("sternenweg");
  if(!platz)return;
  const ui=platz.attachShadow({mode:"open"});
  ui.innerHTML=`<style>
    *{box-sizing:border-box;font:600 14px/1.35 system-ui;color:#f3f6ff}
    button,a{touch-action:manipulation;cursor:pointer;border:0;text-decoration:none}
    button{background:#1a2035;border-radius:28px;min-height:42px;padding:8px 13px}
    #pass{display:flex;align-items:center;gap:9px;background:transparent;padding:6px 2px;width:100%}
    #pass:after{content:"›";font-size:20px}
    strong{font-weight:800;color:#ffda74;white-space:nowrap}
    progress{width:auto;min-width:20px;flex:1;accent-color:#ffd363;height:6px;border:0;border-radius:4px;overflow:hidden}
    progress::-webkit-progress-bar{background:#28324a}progress::-webkit-progress-value{background:linear-gradient(90deg,#60e8d0,#ffe16c)}
    dialog{margin:auto;position:fixed;inset:0;background:radial-gradient(ellipse at 8% 0,#28355b,transparent 300px),#0e1425;border:1px solid #394469;border-radius:26px;padding:0;width:min(94vw,470px);max-height:88dvh;overscroll-behavior:contain}
    dialog::backdrop{background:#030615d9}
    header{padding:14px 16px;position:sticky;top:0;background:#171e35;display:flex;align-items:center;justify-content:space-between;gap:6px}
    h2{margin:0;font-weight:850;font-size:21px}small{display:block;font-size:13px;font-weight:500;color:#c2cce2}
    section{padding:0 14px 16px}p{font-size:13px;color:#d2d9ee}
    a{display:flex;align-items:center;gap:10px;padding:11px 9px;border-bottom:1px solid #fff2}
    a:hover,a:focus-visible{background:#29334e}svg{flex:none}span{flex:1}b{font-size:15px;font-weight:800}
    #route a{background:linear-gradient(96deg,#35415866,transparent);border:1px solid #ffffff24;border-radius:16px;margin:7px 0}
    h3{letter-spacing:.08em;font-size:11px;text-transform:uppercase;color:#7ae8d9;margin:20px 0 6px}
    summary{cursor:pointer;padding:14px 4px}
  </style>
  <button id="pass" type="button" aria-haspopup="dialog"><strong>✦ Sternpass</strong><progress aria-label="Tagessterne" max="9" value="0"></progress><span style="flex:none"></span></button>
  <dialog aria-label="Sternpass"><header><h2>Sternpass</h2><button type="button">Schließen</button></header><section></section></dialog>`;
  const dialog=ui.querySelector("dialog"), pass=ui.querySelector("#pass");
  function zeichne(){
    const heute=new Date(), index=Date.UTC(heute.getFullYear(),heute.getMonth(),heute.getDate())/86400000;
    const route=[liste[index%21],liste[21+index%20],liste[(index+10)%21]];
    const wert=z=>rang(z,stand(z));
    const zahl=route.reduce((a,z)=>a+wert(z),0);
    pass.querySelector("progress").value=zahl;
    pass.querySelector("span").textContent=zahl===9?"Tagesrunde geschafft":"Heute "+zahl+"/9";
    if(!dialog.open)return;
    function karte(z){
      const n=stand(z);
      return '<a href="/'+z.id+'">'+abzeichen(z,wert(z))+'<span><b>'+z.name+'</b><small>'+beschreibung(z,n)+'<br>'+ (karriere(z)>=3?'🏆 '+titel[z.id]:titel[z.id]+' · '+karriere(z)+'/3 ★')+'</small></span><strong>'+sterne(wert(z))+'</strong></a>';
    }
    const bereich=ui.querySelector("section");
    const offen=Array.from(bereich.querySelectorAll("details"),d=>d.open);
    const {level,xp,trophaeen}=sammlung();
    bereich.innerHTML='<h3>Level '+level+' · '+xp+' ★ · '+trophaeen.length+' Pokale</h3><p>Alle 5 Sterne steigst du bis Level 100 auf. Sammle 3 Sterne pro Spiel für einen dauerhaften Titel. Auch über mehrere Tage.</p><p>Drei Spiele pro Tag. Sammle je drei Sterne bis Mitternacht. Dein Fortschritt bleibt in diesem Browser. Bei Minispielen zählen beide Seiten.</p><h3>Tagesrunde · '+zahl+'/9</h3><div id="route">'+route.map(karte).join("")+'</div><h3>Alle Tagesziele · '+liste.reduce((a,z)=>a+wert(z),0)+'/'+(liste.length*3)+'</h3>'+
      ["Große Spiele","Minispiele"].map((titel,i)=>'<details '+(offen[i]?"open":"")+'><summary>'+titel+'</summary>'+liste.filter(z=>!!z.felder===!!i).map(karte).join("")+'</details>').join("");
  }
  pass.onclick=()=>{dialog.showModal();zeichne();};
  ui.querySelector("header button").onclick=()=>dialog.close();
  window.addEventListener("pageshow",zeichne);
  function mitternacht(){
    const dann=new Date();
    dann.setHours(24,0,1,0);
    setTimeout(()=>{zeichne();mitternacht();},Math.max(1000,dann-Date.now()));
  }
  mitternacht();
  new MutationObserver(zeichne).observe(document.getElementById("ich"),{childList:true});
  window.addEventListener("storage",e=>{if(e.key?.startsWith("abanSterne.")||e.key==="abanProfile")zeichne();});
  document.addEventListener("visibilitychange",()=>{if(!document.hidden)zeichne();});
  zeichne();
})();
