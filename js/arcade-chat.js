// Öffentlicher Spielchat und getrennter privater Kurzchat. Jede Unterhaltung gehört zu einem Profil und einer angenommenen Anfrage.
(() => {
  "use strict";
  if (parent !== window || window.ArcadeChat) return;
  const lobby = document.getElementById("roomChat");
  const hub = !!lobby || !!document.getElementById("treff");
  const root = document.createElement("div");
  root.id = "arcadeChat";
  const dom = root.attachShadow({mode:"open"});
  const css = new CSSStyleSheet();
  css.replaceSync(`
    :host{all:initial;display:block;color:#fff9ff;font:500 16px/1.35 system-ui,sans-serif;pointer-events:auto}
    *{box-sizing:border-box}button,input{font:inherit;color:inherit}button{cursor:pointer;touch-action:manipulation;border:0;border-radius:14px;background:#433071;min-height:44px;padding:0 14px;font-weight:700}
    button:hover{filter:brightness(1.18)}button:disabled{opacity:.55;cursor:wait}button:focus-visible,input:focus-visible{outline:3px solid #ffdf77;outline-offset:2px}
    #auf{position:relative;display:flex;gap:7px;align-items:center;padding:0 12px;background:#34205f;border:2px solid #69549e;box-shadow:0 3px 0 #100725}
    #auf svg{width:23px;height:23px;color:#89f5ef}#anz{position:absolute;right:-6px;top:-6px;background:#ffdb65;color:#30172d;border-radius:20px;font-size:13px;min-width:22px;padding:2px 6px}
    :host([hidden]),#anz:empty,[hidden]{display:none!important}
    :host(.spielchat){position:fixed;right:max(8px,env(safe-area-inset-right));top:38%;z-index:2147483645}
    :host(.spielchat) #auf{padding:8px;width:44px;height:44px;justify-content:center;opacity:.94;touch-action:none;box-shadow:0 2px 10px #0006;user-select:none} :host(.spielchat) #auf span{display:none}
    dialog{padding:0;border-radius:24px;background:#20153b;color:#fffaff;border:1px solid #6b56a2;margin:auto;box-shadow:0 24px 100px #070312b0;width:min(425px,96vw);height:min(610px,92dvh);overflow:hidden}
    dialog[open]{display:flex;flex-direction:column}dialog::backdrop{background:#070418a8}
    header,footer,.reihe,form{display:flex;align-items:center;gap:9px}
    header{padding:14px;background:linear-gradient(115deg,#583694,#30225a);flex:none}
    header button{background:#160f35aa;font-size:24px;min-width:42px;padding:0}
    #titel{flex:1;font-size:19px;font-weight:800;overflow-wrap:anywhere}small{display:block;color:#d0c6ea;font-size:13px;font-weight:500}
    main{flex:1;overflow:auto;overscroll-behavior:contain;padding:14px;background:radial-gradient(ellipse at 100% 0,#332156,transparent 72%)}
    .gesicht{display:block;width:43px;height:43px;flex:none;border-radius:14px;background:url(/assets/neon-jump/gesichter.webp) 0 0/600% 400%;border:2px solid #170e32}
    .kontakt{width:100%;background:#37275f;padding:10px;text-align:left;margin:0 0 8px;overflow-wrap:anywhere}
    .kontakt strong{color:#ffe08b;margin-left:auto;font-size:14px}
    .mitte{color:#d3c7ef;text-align:center;font-size:14px;max-width:31ch;margin:15px auto}
    .blase{margin:9px 0;max-width:85%;padding:10px 13px;overflow-wrap:anywhere;white-space:pre-wrap;width:fit-content;background:#49337c;border-radius:16px 16px 16px 4px}
    .eigen{background:#92ecdf;color:#17162d;margin-left:auto;border-radius:16px 16px 4px}
    time{display:block;text-align:right;font-size:11px;opacity:.78;margin-top:3px}
    footer{flex-wrap:wrap;padding:12px;border-top:1px solid #483875;background:#291b4e;justify-content:center}
    footer:empty,#info:empty{display:none}
    form{width:100%}input{flex:1;min-width:0;background:#150e2d;padding:12px 10px;border:1px solid #665196;border-radius:13px}
    input::placeholder{color:#bab2d3}.gelb{background:#ffda60;color:#29183d}
    #info{padding:8px 12px;font-size:14px;background:#532758;color:#ffedbf}
    .dezent{font-size:13px;padding:0 6px;min-height:34px;background:transparent;color:#d7cbea}
    dialog{background:#10172b;border-color:#414e6d}
    header{background:linear-gradient(110deg,#263860,#19454c)}
    main{background:#10172b}
    footer,#auf,.kontakt,.anfrage{background:#1e2b48;border-color:#405373}
    #auf{box-shadow:none;border-radius:50px}
    .anfrage{padding:13px;border-radius:17px;margin-bottom:10px;overflow-wrap:anywhere}
    .anfrage .reihe{margin-bottom:10px}
    .aktionen{display:flex;gap:6px;flex-wrap:wrap}
    .aktionen button{flex:auto;padding:0 9px;background:#334567}
    .aktionen .ja{background:#69eedb;color:#082832}
    h3{font-size:13px;letter-spacing:.08em;text-transform:uppercase;color:#8df3de;margin:6px 0 10px}
    h3:not(:first-child){margin-top:20px}
    .platz{background:linear-gradient(115deg,#12514e,#20385a);border:1px solid #43827f;margin-bottom:16px}
    .raute{background:#91edda;color:#114342;font-size:24px;width:42px;line-height:42px;text-align:center;border-radius:15px}
    .platz small{color:#c5ece7}
    .platzlog .blase{background:#253859;max-width:94%;min-width:53%;padding:10px 13px}
    .platzlog .eigen{background:#93ebd9;color:#103038}
    .autor{display:flex;gap:7px;align-items:center;font-size:13px;margin-bottom:5px}
    .autor .gesicht{width:26px;height:26px;border-radius:9px;border-width:1px}
    .autor time{font-size:12px;margin:0 0 0 auto;white-space:nowrap}
    .datum{font-size:12px;font-weight:700;text-align:center;margin:15px auto;color:#c7d6ea}
    .stummschalten{padding:0;background:transparent;min-width:32px;min-height:30px;font-size:18px}
    @media(max-width:560px){#auf span{display:none}#auf{padding:0 9px}}
    :host(.eingebettet){top:17%;right:6px}
    :host(.spielchat) #anz{right:-3px;top:-5px}
    :host(.spielchat) #auf{border-color:#68e8dc88}
    dialog[open]{max-width:calc(100vw - 12px);max-height:calc(100dvh - 12px);overscroll-behavior:contain}
    footer form{min-width:0}main{min-height:0}input{font-size:16px}
    .reihe span{min-width:0}header button{flex-shrink:0}
    #mehr{display:none}
    :host(.spielchat) #mehr{display:block;font-size:19px}
    dialog.kurz{width:min(330px,88vw);border-radius:17px;box-shadow:0 6px 24px #03091855}
    dialog.kurz::backdrop{background:transparent;backdrop-filter:none}
    .kurz header,.kurz footer{padding:4px 7px;gap:4px}
    .kurz #titel{font-size:16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .kurz #titel small,.kurz header .gesicht,.kurz .autor .gesicht,.kurz .platz small,.kurz h3,.kurz .dezent,.kurz .datum{display:none}
    .kurz main{padding:5px 8px}
    .kurz button{min-height:38px}
    .kurz .kontakt{padding:5px 9px;margin-bottom:5px;font-size:15px}
    .kurz .raute,.kurz .gesicht{width:29px;height:29px;line-height:29px;font-size:17px;border-radius:10px}
    .kurz .blase{padding:5px 9px;margin:4px 0;font-size:15px;max-width:96%}
    .kurz .autor{margin-bottom:1px;gap:4px}
    .kurz .stummschalten{min-height:27px}
    .kurz .mitte{margin:5px auto}
    .kurz form{gap:5px}
    .kurz input{padding:8px;min-height:40px}
    .kurz footer{flex:none;max-height:48%;overflow:auto}
    .kurz footer button{padding:0 10px;font-size:14px}
    .kurz footer small,.kurz #info{font-size:12px;line-height:1.2}
    .kurz #info{padding:4px 7px}
    @media(max-height:450px){header,footer{padding:5px 9px}dialog{height:98dvh}main{padding:5px 12px}}
  `);
  dom.adoptedStyleSheets = [css];
  dom.innerHTML = `<button id="auf" aria-label="Postfach und Chat öffnen" aria-haspopup="dialog"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M6 3h12a4 4 0 0 1 4 4v7a4 4 0 0 1-4 4h-7l-6 4v-4a4 4 0 0 1-3-4V7a4 4 0 0 1 4-4Z"/><path d="M7 9h10M7 13h6"/></svg><span>Postfach</span><b id="anz" aria-live="polite"></b></button>
    <dialog aria-labelledby="titel"><header><button id="zur" aria-label="Zur Chatliste">‹</button><div id="titel"></div><button id="mehr" aria-label="Chat vergrößern">⤢</button><button id="zu" aria-label="Chat schliessen">×</button></header>
    <main></main><div id="info" role="status"></div><footer></footer></dialog>`;
  const $ = s => dom.querySelector(s), fenster = $("dialog"), feld = $("main"), fuss = $("footer");
  const el = (tag, text, cls="") => {
    const n = document.createElement(tag);
    n.className = cls;
    n.textContent = text;
    return n;
  };
  const taste = (t, fn, cls="") => {
    const b = el("button",t,cls);
    b.type = "button";
    b.onclick = fn;
    return b;
  };
  if (lobby) {
    document.getElementById("profile").before(root);
    $("#auf span").textContent="Chat";
  } else if (hub) document.getElementById("ich").before(root);
  else { root.className = "spielchat"; document.body.append(root); }
  // Beim Spielwechsel ist der Seiteninhalt hinter dem Spielrahmen inaktiv.
  const platzhalter=document.createComment("Chat");
  root.before(platzhalter);
  function position(){
    const spiel=document.body.inert && document.body.style.display==="none";
    const voll=document.fullscreenElement;
    const ziel=voll && !voll.matches("canvas,video,iframe") ? voll : spiel ? document.documentElement : platzhalter.parentNode;
    if(!ziel||ziel===root.parentNode)return;
    const offen=fenster.open;
    if(offen)fenster.close();
    if(spiel||ziel===voll)ziel.append(root);
    else platzhalter.after(root);
    root.classList.toggle("spielchat",!!spiel||!!voll||!hub);
    root.classList.toggle("eingebettet",spiel);
    if(offen){fenster.showModal();tastatur()}
  }
  new MutationObserver(position).observe(document.body,{attributes:true,attributeFilter:["inert","style"]});
  document.addEventListener("fullscreenchange",position);
  position();
  const knopf=$("#auf");
  let griff=null,gezogen=false;
  knopf.addEventListener("pointerdown",e=>{
    if(!root.classList.contains("spielchat")||!e.isPrimary)return;
    gezogen=false;griff={id:e.pointerId,y:e.clientY,top:knopf.getBoundingClientRect().top};
    knopf.setPointerCapture(e.pointerId);
  });
  knopf.addEventListener("pointermove",e=>{
    if(griff?.id!==e.pointerId)return;
    const dy=e.clientY-griff.y;
    if(!gezogen&&Math.abs(dy)<7)return;
    gezogen=true;
    root.style.setProperty("top",Math.max(6,Math.min(innerHeight-52,griff.top+dy))/innerHeight*100+"vh","important");
  });
  knopf.addEventListener("lostpointercapture",()=>{griff=null});
  knopf.addEventListener("click",e=>{
    if(gezogen&&e.detail){e.stopImmediatePropagation();e.preventDefault()}
    gezogen=false;
  });
  // Im Spiel bleibt die untere Hälfte für den Blick auf die Steuerung frei.
  // Das modale Fenster fängt den ersten Tipp außerhalb ab, damit kein Schlag ausgelöst wird.
  const duo=document.getElementById("duoChat");
  function anpassen(dialog,mehr,log){
    if(!dialog.open)return;
    const imSpiel=root.classList.contains("spielchat");
    const kurz=imSpiel&&!dialog.classList.contains("gross");
    const v=window.visualViewport,h=v?.height||innerHeight,w=v?.width||innerWidth;
    const oben=v?.offsetTop||0;
    const unten=log.scrollHeight-log.scrollTop-log.clientHeight<35;
    dialog.classList.toggle("kurz",kurz);
    mehr.hidden=!imSpiel;
    mehr.textContent=kurz?"⤢":"⤡";
    mehr.setAttribute("aria-label",kurz?"Chat vergrößern":"Chat verkleinern");
    if(kurz){
      const hoehe=Math.min(260,Math.max(192,h*.34),h-14);
      Object.assign(dialog.style,{position:"fixed",height:hoehe+"px",margin:"0",left:"auto",
        right:"max(7px,env(safe-area-inset-right))",bottom:"auto",
        top:"max("+(oben+7)+"px,env(safe-area-inset-top))",
        maxHeight:"calc("+h+"px - 14px - env(safe-area-inset-top))",maxWidth:Math.max(0,w-14)+"px"});
    }else{
      for(const key of ["position","margin","left","right","bottom","top","height","maxHeight","maxWidth"])dialog.style[key]="";
      dialog.style.maxHeight=Math.max(0,h-16)+"px";
      if(dialog===fenster)dialog.style.height=Math.min(610,h-16)+"px";
      dialog.style.marginBlock="0";
      dialog.style.bottom="auto";
      dialog.style.top=(oben+Math.max(0,(h-dialog.offsetHeight)/2))+"px";
    }
    if(unten)log.scrollTop=log.scrollHeight;
  }
  function einrichten(dialog,mehr,log){
    const messen=()=>anpassen(dialog,mehr,log);
    mehr.onclick=()=>{dialog.classList.toggle("gross");messen()};
    dialog.addEventListener("close",()=>{if(!dialog.open)dialog.classList.remove("gross")});
    dialog.addEventListener("click",e=>{
      if(e.target!==dialog||!dialog.classList.contains("kurz"))return;
      const r=dialog.getBoundingClientRect();
      if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
    });
    new MutationObserver(messen).observe(dialog,{attributes:true,attributeFilter:["open"]});
    return messen;
  }
  const allgemein=einrichten(fenster,$("#mehr"),feld);
  const privat=duo&&document.getElementById("duoMehr")?einrichten(duo,document.getElementById("duoMehr"),document.getElementById("duoLog")):null;
  function tastatur(){allgemein();privat?.()}
  window.addEventListener("resize",tastatur);
  window.visualViewport?.addEventListener("resize",tastatur);
  window.visualViewport?.addEventListener("scroll",tastatur);
  // Eingaben im Dialog dürfen nicht als Bewegungen im Spiel ankommen.
  for (const event of ["keydown","keyup","keypress","pointerdown","pointerup","touchstart","touchend","mousedown","mouseup","click","wheel"])
    dom.addEventListener(event,e=>e.stopPropagation());
  const key = "abanKurzchat1", online = () => window.AbanOnline;
  let daten, wer = "", aktiv = "", personen = [], zeit = 0;
  function laden() {
    let id = "";
    try { id = JSON.parse(localStorage.arcadeVisibleV1 || "null")?.token?.slice(0,16) || ""; } catch {}
    if (id !== wer || !daten) {
      const imPlatz = fenster.open && aktiv === raum;
      wer = id;
      if (!imPlatz) fenster.close();
      personen=[];
      feld.replaceChildren();
      fuss.replaceChildren();
      aktiv = "";
      daten = {owner:id,liste:{},gelesen:[]};
      try {
        const alt = JSON.parse(sessionStorage.getItem(key));
        if (id && alt?.owner === id && alt.liste && Array.isArray(alt.gelesen)) daten = alt;
        else sessionStorage.removeItem(key);
      } catch {}
      if (imPlatz) platz();
    }
    root.hidden = false;
    if (online()) for (const p of online().stumme()) delete daten.liste[p.id];
    for (const [id,d] of Object.entries(daten.liste)) {
      if (d.bis && d.bis <= Date.now()) { delete daten.liste[id]; continue; }
      d.log = d.log.filter(m => m.zeit > Date.now()-180000);
    }
    sichern();
  }
  function sichern() {
    const n = Object.values(daten.liste).filter(d=>d.neu).length;
    const offen = online()?.post?.().filter(b => b.art === "einladung").length || 0;
    $("#anz").textContent = (n + offen) || "";
    const badge = document.getElementById("chatAnzahl");
    if (badge) badge.textContent = $("#anz").textContent;
    if (wer) try {sessionStorage.setItem(key,JSON.stringify(daten,(k,v)=>k==="busy"?undefined:v));} catch {}
  }
  function kontakt(p) {
    return daten.liste[p.id] ||= {id:p.id,name:p.name,bild:p.bild,log:[],status:"",bis:Date.now()+180000};
  }
  function empfang(b) {
    laden();
    if (!wer || daten.gelesen.includes(b.id)) return;
    daten.gelesen = [...daten.gelesen,b.id].slice(-90);
    const d = kontakt({id:b.von,name:b.name,bild:b.bild});
    const vorher = d.status;
    if (b.art === "chatfrage") {
      if (d.status === "an" || (d.status === "wartet" && d.kanal < b.kanal)) return sichern();
      Object.assign(d,{kanal:b.kanal,status:"frage",bis:b.zeit+180000,log:[]});
    } else if (d.kanal !== b.kanal) return sichern();
    else if (b.art === "chatja" && d.status === "wartet") Object.assign(d,{status:"an",bis:b.zeit+1800000});
    else if (b.art === "chatnein" || b.art === "chatende") Object.assign(d,{status:"aus",log:[],bis:Date.now()+180000});
    else if (b.art === "chat" && d.status === "an") d.log = [...d.log,{text:b.text,zeit:b.zeit}].slice(-24);
    else return sichern();
    d.neu = !fenster.open || aktiv !== d.id || document.hidden;
    sichern();
    if (!fenster.open) return;
    if (!aktiv) liste();
    else if (aktiv === d.id) {
      if (vorher === d.status && b.art === "chat") verlauf(d);
      else dialog(d);
    }
  }
  function kopf(name,hinweis,bild) {
    $("#titel").replaceChildren(document.createTextNode(name),el("small",hinweis));
    $("header .gesicht")?.remove();
    if (bild !== undefined) $("#titel").before(online().gesicht(bild));
    $("#zur").hidden = !aktiv;
    $("#info").textContent = "";
    feld.replaceChildren(); fuss.replaceChildren();
  }
  const status = {frage:"Chat-Anfrage",wartet:"Anfrage gesendet",an:"Privater Chat",aus:"Chat beendet"};
  function anfragen() {
    const post = online()?.post?.() || [];
    if (!post.length) return;
    feld.append(el("h3","Benachrichtigungen"));
    for (const b of post) {
      const box=el("section","","anfrage"), oben=el("div","","reihe"), aktionen=el("div","","aktionen");
      const art = {einladung:" lädt dich ein", gruss:" winkt dir", ja:" kommt dazu", gleich:" kommt gleich", nein:" hat abgesagt"};
      const wer=el("b",b.name + (art[b.art] || ""));
      const spiel=online().SPIELE[b.spiel]?.n || "";
      const bis=new Date(b.zeit+180000).toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"});
      wer.append(el("small",spiel + (b.art==="einladung" ? " · bis " + bis + " Uhr" : "")));
      oben.append(online().gesicht(b.bild),wer);
      function aktion(text,art,klasse) {
        aktionen.append(taste(text,async()=>{
          for (const k of aktionen.children) k.disabled=true;
          const ok=await online().antworte(b.id,art);
          if (ok && art==="ja") fenster.close();
          else if (!ok) {
            for (const k of aktionen.children) k.disabled=false;
            $("#info").textContent="Antwort nicht gesendet. Aktualisiere die Liste.";
          }
        },klasse));
      }
      if (b.art==="einladung") { aktion("Mitspielen","ja","ja"); aktion("Nein","nein"); }
      else { if (b.art==="gruss") aktion("Zurückwinken","gruss","ja"); aktion("Schliessen","weg"); }
      box.append(oben,aktionen); feld.append(box);
    }
  }
  // Nur dieser ausdrücklich öffentliche Raum verwendet den gemeinsamen Verlauf.
  const raum = "alle";
  let generation = 0, abruf = false, beitraege = [], eigeneId = "", signatur = "";
  // Nach dem Abmelden wechselt die Online-ID. Nur IDs bestätigter Beiträge
  // dem lokalen Profil zuordnen, nie anhand von Spitzname oder Figur raten.
  function profilId(){
    try {return JSON.parse(localStorage.abanProfile).aktiv || ""} catch {return ""}
  }
  function meineBeitraege(profil,neu){
    const ids=new Map(), key="abanPlatzEigene1";
    if(!profil)return ids;
    try {
      const vorher=localStorage.getItem(key);
      const daten=JSON.parse(vorher || "[]");
      const aktuell=new Set(JSON.parse(localStorage.abanProfile).liste.map(p=>p.id));
      const grenze=Date.now()-604800000;
      const alle=daten.filter(m=>aktuell.has(m.profil)&&m.zeit>grenze);
      for(const m of alle)if(m.profil===profil)ids.set(m.id,m.zeit);
      for(const m of neu)if(m.zeit>grenze&&!ids.has(m.id)){
        alle.push({profil,id:m.id,zeit:m.zeit});
        ids.set(m.id,m.zeit);
      }
      const wert=JSON.stringify(alle.sort((a,b)=>a.zeit-b.zeit).slice(-100));
      if(wert!==vorher && (vorher||alle.length))localStorage.setItem(key,wert);
    } catch { /* Ohne lokalen Speicher bleibt die laufende Online-ID gültig. */ }
    return ids;
  }
  async function platzAPI(action,mehr={}) {
    let token;
    try {token=JSON.parse(localStorage.arcadeVisibleV1 || "null")?.token} catch {}
    const ab = new AbortController(), timer = setTimeout(()=>ab.abort(),10000);
    try {
      const r = await fetch("/api/arcade-online",{
        method:"POST", headers:{"Content-Type":"application/json"},cache:"no-store",
        signal:ab.signal,body:JSON.stringify({action,token,...mehr})
      });
      if (!r.ok) throw Object.assign(new Error("Chat"),{status:r.status});
      return await r.json();
    } finally {clearTimeout(timer)}
  }
  function zeichnePlatz(neu,unten=false) {
    const stumm = new Set(online().stumme().map(p=>p.id));
    const gesammelt = new Map();
    for(const m of [...beitraege,...neu]) if(m.zeit>Date.now()-604800000) gesammelt.set(m.id,m);
    beitraege=[...gesammelt.values()].sort((a,b)=>a.zeit-b.zeit||b.id.localeCompare(a.id)).slice(-100);
    const sichtbar=beitraege.filter(m=>!stumm.has(m.von));
    const meine=meineBeitraege(profilId(),sichtbar.filter(m=>m.von===eigeneId));
    const vonMir=m=>m.von===eigeneId || meine.has(m.id);
    const stamp=eigeneId+"|"+sichtbar.map(m=>m.id+Number(vonMir(m))).join();
    if(stamp===signatur)return;
    const folgen=unten || !signatur || feld.scrollHeight-feld.scrollTop-feld.clientHeight<65;
    const abstand=feld.scrollHeight-feld.scrollTop;
    signatur=stamp;
    const log=el("div","","platzlog");
    log.setAttribute("role","log");
    if(!sichtbar.length) log.append(el("p","Noch keine Nachrichten.","mitte"));
    let tag="";
    for(const m of sichtbar) {
      const datum=new Date(m.zeit), d=datum.toLocaleDateString("de-DE",{weekday:"short",day:"2-digit",month:"2-digit",year:"numeric"});
      if(d!==tag){log.append(el("div",d,"datum"));tag=d}
      const ich=vonMir(m), box=el("article","",ich?"blase eigen":"blase");
      const kopf=el("div","","autor"), uhr=el("time",datum.toLocaleTimeString("de-DE",{hour:"2-digit",minute:"2-digit"}));
      uhr.dateTime=datum.toISOString();uhr.title=datum.toLocaleString("de-DE");
      kopf.append(online().gesicht(m.bild),el("b",m.name+(ich?" · Du":"")),uhr);
      box.append(kopf,el("div",m.text));
      if(!ich) {
        const mute=taste("···",()=>{
          if(!confirm(m.name+" stummschalten? Die Beiträge werden für dich ausgeblendet."))return;
          online().stumm({id:m.von,name:m.name});zeichnePlatz([]);
        },"stummschalten");
        mute.setAttribute("aria-label",m.name+" stummschalten");
        kopf.append(mute);
      }
      log.append(box);
    }
    feld.replaceChildren(log);
    feld.scrollTop=folgen?feld.scrollHeight:feld.scrollHeight-abstand;
  }
  async function platzLaden() {
    if(abruf||aktiv!==raum||document.hidden)return;
    const g=generation;
    abruf=true;
    try {
      const r=await platzAPI("platz");
      if(g!==generation||aktiv!==raum)return;
      eigeneId=r.ich;
      zeichnePlatz(r.beitraege);
      if($("#info").textContent.startsWith("Verlauf"))$("#info").textContent="";
    } catch {
      if(g===generation&&aktiv===raum){
        feld.querySelector(".laedt")?.remove();
        $("#info").textContent="Verlauf offline · Neuer Versuch folgt";
      }
    } finally {if(g===generation)abruf=false}
  }
  function platz() {
    aktiv=raum;generation++;abruf=false;beitraege=[];eigeneId="";signatur="";
    kopf("Chat für alle","Öffentlich · 100 Beiträge · 7 Tage");
    feld.append(el("p","Verlauf wird geladen …","mitte laedt"));
    if(wer){
      const form=el("form",""),input=el("input",""),send=el("button","Senden","gelb");
      input.maxLength=96;input.placeholder="An alle schreiben …";input.autocomplete="off";
      input.setAttribute("aria-label","Öffentliche Nachricht");
      form.append(input,send);
      fuss.append(el("small","Alle können mitlesen. Bitte keine privaten Daten."),form);
      form.onsubmit=async e=>{
        e.preventDefault();
        const text=input.value.trim(),g=generation,profil=profilId();
        if(!text||send.disabled)return;
        input.readOnly=send.disabled=true;
        $("#info").textContent="";
        try {
          const r=await platzAPI("schreiben",{text,oeffentlich:true});
          if(profil===profilId())meineBeitraege(profil,[r.beitrag]);
          if(aktiv!==raum||generation!==g)return;
          eigeneId=r.beitrag.von;zeichnePlatz([r.beitrag],true);input.value="";
        } catch(err) {
          if(aktiv===raum&&generation===g)$("#info").textContent=err.status===409?"Bitte im Profil wieder online gehen.":err.status===429?"Bitte kurz warten und erneut senden.":"Senden nicht bestätigt. Prüfe den Verlauf.";
        } finally {input.readOnly=send.disabled=false;if(form.isConnected)input.focus()}
      };
    } else {
      if(!hub){spielAnmeldung();platzLaden();return}
      const anmelden=taste("Zum Schreiben online gehen",async()=>{
        if(!online().platzAnmelden){fenster.close();profil();return}
        anmelden.disabled=true;
        const ok=await online().platzAnmelden();
        if(ok)laden();
        else if(anmelden.isConnected){
          anmelden.disabled=false;
          $("#info").textContent="Anmeldung fehlgeschlagen. Bitte erneut versuchen.";
        }
      },"gelb");
      fuss.append(el("small","Dein Spielname und deine Figur werden online sichtbar."),anmelden);
    }
    platzLaden();
  }
  function platzKnopf(){
    const b=taste("",platz,"reihe kontakt platz");
    const name=el("span","Chat für alle");
    name.append(el("small","Öffentlicher Verlauf · 7 Tage"));
    b.append(el("b","#","raute"),name,el("strong","›"));feld.append(b);
  }
  function spielAnmeldung(){
    const name=el("input","");
    name.type="text";name.maxLength=20;name.placeholder="Spielname";name.setAttribute("aria-label","Spielname");
    let bild=0;
    try{
      const p=JSON.parse(localStorage.abanProfile||"null");
      const ich=p?.liste.find(q=>q.id===p.aktiv);
      name.value=ich?.name||JSON.parse(localStorage.abanArcade||"null")?.name||"";
      bild=ich?.bild||0;
    }catch{}
    const form=el("form",""),an=el("button","Online gehen","gelb");
    form.append(name,an);
    fuss.append(el("small","Dein Spielname und deine Figur werden öffentlich sichtbar."),form);
    form.onsubmit=async e=>{
      e.preventDefault();
      if(!name.value.trim()||an.disabled){name.focus();return}
      an.disabled=true;
      try{
        if(!await online().anmelden(name.value.trim(),bild))throw Error();
        laden();
        if(fenster.open&&aktiv!==raum)zeige();
      }catch{
        $("#info").textContent="Anmeldung fehlgeschlagen. Prüfe deinen Namen und die Verbindung.";
      }finally{an.disabled=false}
    };
  }
  function profil() {
    document.getElementById(lobby ? "friends" : "ich")?.click();
  }
  function liste() {
    aktiv = "";
    kopf(root.classList.contains("spielchat")?"Chat":"Postfach","Chat, Spielanfragen und Nachrichten");
    const duo=document.getElementById("duoText");
    if(lobby && duo?.onclick && document.body.inert){
      feld.append(taste("Privater Raumchat",()=>{fenster.close();duo.click()},"kontakt"));
    }
    platzKnopf();
    if (!wer) {
      if(!root.classList.contains("spielchat"))feld.append(el("p","Geh online, um anderen eine Chat-Anfrage zu schicken. Dein Spitzname und deine Figur werden dann sichtbar.","mitte"));
      if(!hub){spielAnmeldung();return}
      if (lobby) {
        const an=taste("Online gehen",async()=>{
          an.disabled=true;
          if (await online().platzAnmelden()) zeige();
          else {an.disabled=false;$("#info").textContent="Anmeldung fehlgeschlagen."}
        },"gelb");
        fuss.append(an);
      } else fuss.append(taste("Zum Profil",()=>{fenster.close();profil();},"gelb"));
      return;
    }
    anfragen();
    if(!hub)fuss.append(taste("Offline gehen",async()=>{
      await online().abmelden();laden();zeige();
    },"dezent"));
    feld.append(el("h3","Private Chats"));
    const alle = new Map();
    for (const q of Object.values(daten.liste).filter(d=>d.status)) alle.set(q.id,q);
    for (const q of (online().leute || personen)) if (!q.self && !alle.has(q.id)) alle.set(q.id,q);
    if (!alle.size) feld.append(el("p","Niemand für einen privaten Chat online.","mitte"));
    for (const q of [...alle.values()].sort((x,y)=>Number(!!y.neu)-Number(!!x.neu))) {
      const b = taste("",()=>dialog(kontakt(q)),"reihe kontakt"), n=el("span",q.name);
      n.append(el("small",status[q.status] || online().SPIELE[q.spiel]?.n || "Online"));
      b.append(online().gesicht(q.bild),n,el("strong",q.neu?"Neu":"›"));
      feld.append(b);
    }
    fuss.append(taste("Aktualisieren",aktualisieren));
  }
  async function aktualisieren() {
    if (!wer || !online()) return;
    if (hub) return online().auffrischen();
    if(online().hier==="menschheit")online().auffrischen();
    try {
      personen = await online().kontakte();
      if (fenster.open && !aktiv) liste();
    } catch { $("#info").textContent="Die Online-Liste ist gerade nicht verfügbar."; }
  }
  function verlauf(d) {
    const log = el("div","");
    log.setAttribute("role","log");
    for (const m of d.log) {
      const b = el("div",m.text,m.ich?"blase eigen":"blase");
      b.append(el("time",new Date(m.zeit).toLocaleTimeString("de-CH",{hour:"2-digit",minute:"2-digit"})));
      log.append(b);
    }
    feld.replaceChildren(el("p","Nachrichten verschwinden nach 3 Minuten. Behalte persönliche Daten für dich.","mitte"),log);
    feld.scrollTop = feld.scrollHeight;
  }
  async function sende(d,art,text) {
    if (d.busy || daten.liste[d.id] !== d) return;
    d.busy=true;
    $("#info").textContent="";
    try {
      const r = await online().chat(d.id,art,d.kanal,text);
      if (d !== daten.liste[d.id]) return;
      d.kanal=r.kanal;
      if (art==="chat") {
        d.log=[...d.log,{text,zeit:r.zeit,ich:true}].slice(-24);
        if (aktiv===d.id) { $("input").value=""; verlauf(d); $("input").focus(); }
      } else {
        d.status=art==="chatfrage"?"wartet":art==="chatja"?"an":"aus";
        d.bis=r.zeit+(d.status==="an"?1800000:180000);
        d.log=[];
        if (aktiv===d.id) dialog(d);
      }
    } catch(e) {
      if (aktiv===d.id) $("#info").textContent=e.status===403 || e.status===409 ? "Die Freigabe ist abgelaufen. Öffne den Chat erneut." : "Nicht gesendet. Warte kurz und versuch es erneut.";
    } finally { delete d.busy; sichern(); }
  }
  function dialog(d) {
    aktiv=d.id;
    d.neu=false;
    sichern();
    kopf(d.name,status[d.status] || "Privater Chat",d.bild);
    if (d.status==="an") {
      verlauf(d);
      const form=el("form",""), input=el("input","");
      input.placeholder="Nachricht schreiben …"; input.maxLength=96;input.autocomplete="off";
      input.setAttribute("aria-label","Nachricht");
      const send=el("button","Senden","gelb");
      form.append(input,send); fuss.append(form);
      form.onsubmit=async e=>{
        e.preventDefault();
        const t=input.value.trim();
        if (!t || d.busy) return;
        send.disabled=true; input.readOnly=true;
        await sende(d,"chat",t);
        send.disabled=false; input.readOnly=false;
      };
      fuss.append(taste("Chat beenden",()=>sende(d,"chatende"),"dezent"));
    } else if (d.status==="wartet") {
      feld.append(el("p","Deine Anfrage ist unterwegs. Du kannst weiterspielen. Die Chat-Schaltfläche zeigt dir die Antwort an.","mitte"));
    } else {
      const frage=d.status==="frage";
      feld.append(el("p",frage?d.name+" möchte mit dir schreiben.":"Schicke eine Anfrage, um mit "+d.name+" zu schreiben.","mitte"),el("p","Ihr entscheidet beide. Der Chat läuft 30 Minuten. Teile keine persönlichen Daten.","mitte"));
      fuss.append(taste(frage?"Annehmen":"Chat anfragen",()=>sende(d,frage?"chatja":"chatfrage"),"gelb"));
      if (frage) fuss.append(taste("Ablehnen",()=>sende(d,"chatnein")));
    }
    fuss.append(taste("Stummschalten",()=>{online().stumm({id:d.id,name:d.name});delete daten.liste[d.id];sichern();liste();},"dezent"));
  }
  function zeige(p) {
    laden();
    if (!online()) return;
    if (p && wer) dialog(kontakt(p)); else { liste(); aktualisieren(); }
    if (!fenster.open) {
      fenster.showModal();tastatur();
      if (wer) online().auffrischen();
    }
    if (p) feld.scrollTop=feld.scrollHeight;
  }
  $("#auf").onclick=()=>zeige();
  const zugang = lobby || document.getElementById("appChat");
  if (zugang) zugang.onclick=()=>zeige();
  $("#zur").onclick=liste;
  $("#zu").onclick=()=>fenster.close();
  fenster.onclose=()=>{if(!fenster.open)aktiv="";};
  window.ArcadeChat={zeige,empfang,offen:()=>fenster.open};
  addEventListener("arcade-post",()=>{laden();if(fenster.open && !aktiv)liste();});
  addEventListener("arcade-leute",()=>{laden();if(fenster.open && !aktiv)liste();});
  addEventListener("storage",laden);
  setInterval(()=>{
    if(fenster.open && aktiv===raum){laden();platzLaden();return}
    const vorher=daten.liste[aktiv]?.log.length;
    laden();
    const d=daten.liste[aktiv];
    if (fenster.open && aktiv && !d) liste();
    else if (fenster.open && d && vorher!==d.log.length) verlauf(d);
  },5000);
  laden();
})();
