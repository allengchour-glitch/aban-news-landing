// Ein gemeinsamer Ausgang, auch wenn die Spielauswahl selbst den Online-Rahmen hält.
(() => {
  "use strict";
  if (window !== top || document.getElementById("abanSpielmenue")) return;
  const seite = location.pathname.replace(/\.html$/, "");
  const auswahl = seite === "/spiele", duell = seite === "/spiele-duell";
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
      dialog::backdrop{background:#060b1cb3}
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
      <button type="button" id="wechsel" hidden>Spiel wechseln</button>
      <a href="/spiele" target="_top">Zur Spieleseite</a>
      <p hidden>Mit „Zur Spieleseite“ verlässt du die Online-Runde.</p>
    </nav></dialog>`;
  const rand=ui.querySelector("#rand"), box=ui.querySelector("dialog");
  const wechsel=ui.querySelector("#wechsel");
  const rahmen=()=>document.getElementById("koopWechsel")?.shadowRoot?.getElementById("open");
  const offen=()=>!!window.KoopRaum?.spiel;
  let verschoben=false;
  function freieKante(){
    if(verschoben || rand.hidden || box.open)return;
    if(document.querySelector(".edition[data-game]:not(.hide),body[data-blatt=titel]") || seite==="/kritzelblitz" || window.KoopRaum?.spiel==='kritzelblitz'){
      rand.style.setProperty("--position","max(10px,env(safe-area-inset-top))");
      return;
    }
    const x=rand.getBoundingClientRect().left+32;
    for(const prozent of [36,26,46,18,57,66,76]){
      const y=innerHeight*prozent/100;
      if(y+52>innerHeight)continue;
      const belegt=[3,23,43].some(d=>document.elementsFromPoint(x,y+d).some(el=>
        el!==host && el.closest("button,a,input,select,textarea,[role=button],h1,h2,label")));
      if(!belegt){
        rand.style.setProperty("--position",prozent+"%");
        break;
      }
    }
  }
  function platzieren(){
    const raum=duell && document.querySelector("#room:not([hidden])");
    rand.hidden=((auswahl || duell) && !offen() && !raum) || (seite==="/versteck" && !!document.querySelector("dialog[open]"));
    if(rand.hidden)box.close();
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
  addEventListener("resize",freieKante);
  document.addEventListener("fullscreenchange",platzieren);
  platzieren();
})();
