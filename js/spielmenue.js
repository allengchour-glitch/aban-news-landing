// Ein gemeinsamer Ausgang, auch wenn die Spielauswahl selbst den Online-Rahmen hält.
(() => {
  "use strict";
  if (window !== top || document.getElementById("abanSpielmenue")) return;
  const seite = location.pathname.replace(/\.html$/, "");
  const auswahl = seite === "/spiele", duell = seite === "/spiele-duell";
  const auswahlspiel={
    "neon-dungeon":"dungeon","neon-wildnis":"wildnis","neon-park":"park","neon-jump":"sprung",
    "neon-jump-kampagne":"jump","neon-racer":"racer","prisma-rallye":"rallye","neon-flug":"flug",
    "neon-survivor":"survivor","neon-zusammen":"zusammen","tempel-kampagne":"tempel","nexus-wacht":"wacht",
    "rift-rush":"rift","wortbruecke":"bruecke","wort-des-tages":"wort","kritzelblitz":"kritzelblitz","schnippkick":"schnippkick","tischkicker":"tischkicker","kaefigkick":"kaefigkick","city-empire":"cityempire",
    "minigolf":"minigolf","traumhaus":"traumhaus","menschheit":"menschheit","lebenspfad":"lebenspfad"
  }[seite.slice(1)];
  const host = document.createElement("div");
  host.id = "abanSpielmenue";
  const ui = host.attachShadow({mode:"open"});
  ui.innerHTML = `
    <style>
      :host{all:initial!important;display:contents!important}
      *{box-sizing:border-box;font:650 16px/1.35 system-ui,sans-serif}
      [hidden]{display:none!important}
      button,a{cursor:pointer;touch-action:manipulation;display:flex;align-items:center;justify-content:center;text-decoration:none;color:#fff;border:1px solid #ffffff33;border-radius:14px;background:#29324a;min-height:46px;padding:10px;gap:8px}
      button:focus-visible,a:focus-visible{outline:3px solid #ffdb76;outline-offset:2px}
      #rand{position:fixed;inset:auto auto auto env(safe-area-inset-left,0px);top:var(--position,36%);z-index:2147483646;flex-direction:column;gap:1px;width:45px;min-height:46px;padding:4px 1px;background:#10192fee;border-radius:0 15px 15px 0;box-shadow:0 3px 12px #07152445;font-size:11px;touch-action:none;user-select:none}
      svg{width:20px;height:17px;color:#74f4df}
      dialog{position:fixed;inset:0;margin:auto;width:min(310px,90vw);max-height:88dvh;overflow:auto;color:white;background:#141b30;border:1px solid #ffffff36;box-shadow:0 15px 60px #0007;border-radius:24px;padding:20px}
      dialog::backdrop{background:#060b1cb3;backdrop-filter:blur(6px)}
      #suchen{background:#24364f;color:#bdfdf4;border-color:#477979}
      button:active,a:active{transform:translateY(2px)}
      button:focus-visible,a:focus-visible{outline:3px solid #ffcf65}
      nav{display:grid;gap:10px}
      h2{font-size:22px;margin:0 0 4px}
      p{margin:0;font-size:14px;color:#c9d2ea}
      #weiter{background:#80f1dc;color:#102330}
      a{background:#1c263f}
    </style>
    <button id="rand" type="button" aria-haspopup="dialog" aria-label="Spielmenü öffnen">
      <svg aria-hidden="true" viewBox="0 0 22 18"><path d="M2 3h18M2 9h18M2 15h12" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>Menü
    </button>
    <dialog aria-labelledby="titel"><nav>
      <h2 id="titel">Spielmenü</h2>
      <button type="button" id="weiter" autofocus>Weiterspielen</button>
      <button type="button" id="suchen" hidden>Öffentlich spielen</button>
      <button type="button" id="wechsel" hidden>Spiel wechseln</button>
      <a href="/spiele" target="_top">Zur Spieleseite</a>
      <p hidden>Mit „Zur Spieleseite“ verlässt du die Online-Runde.</p>
    </nav></dialog>`;
  const rand=ui.querySelector("#rand"), box=ui.querySelector("dialog");
  const suche=ui.querySelector("#suchen");
  suche.onclick=()=>import("/js/arcade-suche.mjs?v=1").then(mod=>mod.suchen(auswahlspiel,suche))
    .catch(()=>location.assign("/spiele?suche="+auswahlspiel));
  const wechsel=ui.querySelector("#wechsel");
  const rahmen=()=>document.getElementById("koopWechsel")?.shadowRoot?.getElementById("open");
  const offen=()=>!!window.KoopRaum?.spiel;
  const recht=document.getElementById("aban-recht");
  if(recht && recht.querySelector("a")){
    const zeile=document.createElement("div");
    zeile.style.cssText="display:flex;flex-wrap:wrap;gap:10px;justify-content:center";
    for(const link of recht.querySelectorAll("a")){
      const kopie=link.cloneNode(true);
      kopie.style.cssText="min-height:34px;padding:3px;border:0;font-size:13px;color:#d6e4ff;background:none;text-decoration:underline";
      zeile.append(kopie);
    }
    box.querySelector("nav").append(zeile);
    recht.hidden=true;
  }
  let verschoben=false;
  function freieKante(){
    if(seite==="/traumhaus"){
      rand.style.left="var(--haus-x,0px)";
      rand.style.visibility="var(--haus-sicht,visible)";
      rand.style.borderRadius="14px";
      rand.style.zIndex="24";
      if(!verschoben)rand.style.setProperty("--position","var(--haus-y,36%)");
      return;
    }
    if(verschoben || rand.hidden || box.open)return;
    if(document.querySelector("body.mixArcade .top")){
      rand.style.setProperty("--position","max(8px,env(safe-area-inset-top))");
      return;
    }
    if(duell && ["racer","sprung"].includes(window.KoopRaum?.spiel)){
      rand.style.setProperty("--position","44%");
      return;
    }
    if(seite==="/kritzelblitz" || document.querySelector(".edition[data-game]:not(.hide),body[data-blatt=titel]")?.getClientRects().length || window.KoopRaum?.spiel==='kritzelblitz'){
      rand.style.setProperty("--position","max(10px,env(safe-area-inset-top))");
      return;
    }
    if(seite==="/wortbruecke" || seite==="/wort-des-tages"){
      rand.style.setProperty("--position","max(6px,env(safe-area-inset-top))");
      return;
    }
    if(seite==="/neon-flug" && !document.querySelector("#hud:not([hidden])")){
      rand.style.setProperty("--position","max(66px,calc(env(safe-area-inset-top) + 56px))");
      return;
    }
    if(document.getElementById("tutOv")?.getClientRects().length){
      rand.style.setProperty("--position","max(8px,env(safe-area-inset-top))");
      return;
    }
    if(seite==="/tempel-kampagne" && document.querySelector("#menue #start")?.getClientRects().length){
      rand.style.setProperty("--position","max(7px,env(safe-area-inset-top))");
      return;
    }
    const x=rand.getBoundingClientRect().left+32;
    const blocker=[...document.querySelectorAll("#hud>*,#railHud,#bahn,#titel h1,.wordmark,.zeile,#slots,#modusWahl button")].map(el=>el.getBoundingClientRect());
    for(const prozent of [26,36,46,18,57,66,76,8]){
      const y=innerHeight*prozent/100;
      if(y+52>innerHeight || blocker.some(r=>r.width && r.left<x+16 && r.right>x-32 && r.bottom>y && r.top<y+48))continue;
      const belegt=[3,23,43].some(d=>document.elementsFromPoint(x,y+d).some(el=>
        el!==host && el.closest("button,a,input,select,textarea,[role=button],h1,h2,label,p,summary,.bridge,.keyboard")));
      if(!belegt){
        rand.style.setProperty("--position",prozent+"%");
        break;
      }
    }
  }
  function platzieren(){
    const raum=duell && document.querySelector("#room:not([hidden])");
    rand.hidden=((auswahl || duell) && !offen() && !raum) || (seite==="/versteck" && !!document.querySelector("dialog[open]")) ||
      (seite==="/menschheit" && !!document.querySelector("#questbuch[open],#baukasten[open],#kmBlatt[open],#weltgeschichte[open],#bewohnerBlick[open]"));
    if(duell && raum && !offen() && !window.KoopRaum?.spiel){
      // In der Lobby hat der Ausgang einen eigenen Platz neben dem Raumcode.
      const platz=document.getElementById("raumMenue");
      if(platz){
        platz.hidden=false;
        platz.onclick=zeige;
        rand.hidden=true;
      }
    }
    if(rand.hidden&&!raum)box.close();
    // Native Dialoge machen außerhalb liegende Bedienelemente inaktiv.
    const ziel=Array.from(document.querySelectorAll("dialog[open]")).at(-1) ||
      document.fullscreenElement || document.documentElement;
    if(host.parentNode!==ziel){
      box.close();
      ziel.append(host);
    }
    requestAnimationFrame(freieKante);
  }
  function zeige(){
    const taste=rahmen();
    suche.hidden=!auswahlspiel || offen() || !!location.hash || document.body.hasAttribute("data-online-gruppe");
    wechsel.hidden=!taste || taste.hidden || !offen();
    wechsel.textContent=taste?.getAttribute("aria-label") || "Spiel wechseln";
    ui.querySelector("p").hidden=!(offen() || duell || document.body.hasAttribute("data-online-gruppe"));
    if(window.Sternpass){
      let ziel=ui.querySelector("#tagesziel");
      if(!ziel){
        ziel=document.createElement("small");
        ziel.id="tagesziel";ziel.style.cssText="color:#ffdc87;font-size:14px";
        box.querySelector("nav").prepend(ziel);
      }
      ziel.textContent=window.Sternpass.text();
      ziel.hidden=innerHeight<550;
      let motiv=ui.querySelector("#motiv");
      if(!motiv){
        motiv=document.createElement("div");
        motiv.id="motiv";
        box.querySelector("#titel").after(motiv);
      }
      motiv.hidden=innerHeight<550;
      if(!motiv.hidden)window.Sternpass.karte?.(motiv);
    }
    box.showModal();
  }
  rand.onclick=zeige;
  ui.querySelector("#weiter").onclick=()=>box.close();
  wechsel.onclick=()=>{box.close();rahmen()?.click()};
  box.onclick=e=>{if(e.target===box)box.close()};
  // Die Lasche kann am linken Rand verschoben werden, falls dort ein Spielknopf liegt.
  let zug;
  rand.addEventListener("pointerdown",e=>{
    zug={id:e.pointerId,y:e.clientY,oben:rand.getBoundingClientRect().top};
    rand.setPointerCapture(e.pointerId);
  });
  rand.addEventListener("pointermove",e=>{
    if(zug?.id!==e.pointerId || (!zug.bewegt && Math.abs(e.clientY-zug.y)<7))return;
    verschoben=zug.bewegt=true;
    const y=Math.max(8,Math.min(innerHeight-58,zug.oben+e.clientY-zug.y));
    rand.style.setProperty("--position",100*y/innerHeight+"%");
  });
  rand.addEventListener("click",e=>{
    if(zug?.bewegt && e.detail){e.stopImmediatePropagation();e.preventDefault()}
    zug=null;
  },true);
  rand.addEventListener("pointercancel",()=>{zug=null});
  for(const typ of ["keydown","keyup","pointerdown","pointerup","touchstart","touchmove","touchend","click"])
    ui.addEventListener(typ,e=>e.stopPropagation());
  const beobachter=new MutationObserver(platzieren);
  beobachter.observe(document.body,{subtree:true,attributes:true,attributeFilter:["open","inert"]});
  const raum=document.getElementById("room");
  if(duell && raum)beobachter.observe(raum,{attributes:true,attributeFilter:["hidden"]});
  addEventListener("koopstand",platzieren);
  addEventListener("pageshow",platzieren);
  let pruefen=0;
  function nachWechsel(){
    clearTimeout(pruefen);
    pruefen=setTimeout(freieKante,200);
  }
  const sichtwechsel=new MutationObserver(nachWechsel);
  for(const el of document.querySelectorAll("#start,#ov,#menu,#menue,#hud,#lobby,#spiel,#titel,#rotHint,#eingang")){
    sichtwechsel.observe(el,{attributes:true,attributeFilter:el.id==="ov"?["hidden","class","inert","style"]:["hidden","class","inert"]});
  }
  if(seite==="/lebenspfad")document.addEventListener("click",nachWechsel,true);
  addEventListener("resize",nachWechsel);
  document.addEventListener("fullscreenchange",platzieren);
  platzieren();
})();
