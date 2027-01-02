// Die Mix Arena besitzt die Musik auch während der eingebetteten Runden.
(function(){
  "use strict";
  const slug = location.pathname.split("/").pop().replace(/\.html$/, "");
  const arena = !slug || slug === "index" || slug === "minispiele";
  const embedded = !arena && parent !== window && new URLSearchParams(location.search).has("mix");
  const groups = [
    ["boxengasse","auto-rennen","pong","elfmeter","tauziehen","schlange-duell"],
    ["papiermond","memory","drei-gewinnt","vier-gewinnt","hoch-tief","mathe-duell","quiz-buzzer"],
    ["funken","reaktions-duell","punkte-jagd","farb-klick","simon"],
    ["pendel","tap-duell"],
    ["spielwiese","ballon-pump","maulwurf","schere-stein-papier","stapel-turm"]
  ];
  const group = name => groups.find(a=>a.includes(name)) || groups[3];
  let enabled = true;
  try { enabled = localStorage.getItem("aban-mini-audio") !== "off"; } catch {}
  let bus;
  try { if (embedded) bus = parent.MiniSound?.bus; } catch {}
  bus ||= new window.ArcadeMixer("aban-16-mix", enabled);
  function select(name) {
    bus.select(name === "simon" || name === "tap-duell" ? group(name)[0] : "aban-16-mix");
    bus.music = name === "simon" ? .055 : name === "tap-duell" ? .19 : .31;
    bus.effects = .72;
    bus.mix();
  }
  select(slug);
  const root = [294,330,392,440,494,523,587][Math.max(0,group(slug).indexOf(slug)-1)];
  let lastTap = -100;
  // Ein kurzer Lichtkranz am Treffer. Keine Animation auf Wunsch oder unter dem Menü.
  let contact, lastFlash=-500;
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  function flash(kind) {
    if (still.matches || !document.body.animate || document.hidden) return;
    const now = performance.now();
    if (now-lastFlash<130) return;
    lastFlash=now;
    const here=contact && now-contact.t<550 ? contact : {x:innerWidth*.5,y:innerHeight*.44};
    const win=kind==="win"||kind==="goal";
    const color=kind==="miss"?"#ff6557":kind==="drop"?"#59e6fa":"#ffc145";
    const burst=document.createElement("div");
    burst.setAttribute("aria-hidden","true");
    burst.style.cssText="position:fixed;pointer-events:none;z-index:9000;width:0;height:0;left:"+here.x+"px;top:"+here.y+"px";
    document.body.append(burst);
    const count=win?16:8;
    for(let i=0;i<count;i++){
      const a=i*2*Math.PI/count, r=(win?90:38)+(i%3)*10;
      const ray=document.createElement("i");
      ray.style.cssText="position:absolute;pointer-events:none;width:4px;height:10px;border-radius:4px;box-shadow:0 0 6px "+color+";background:"+(i%3?color:"#fff");
      burst.append(ray);
      const angle="rotate("+a+"rad) translateY(";
      ray.animate([{transform:angle+"12px)",opacity:1},{transform:angle+r+"px) scale(.35)",opacity:0}],{duration:win?600:365,easing:"ease-out",fill:"both"});
    }
    setTimeout(()=>burst.remove(),650);
  }
  function cue(kind) {
    if (["point","goal","win","drop","miss","pop"].includes(kind)) flash(kind);
    if (!bus.enabled || !bus.ctx || document.hidden) return;
    const n = bus.note.bind(bus);
    if (kind === "pulse") {
      n(176,54,.25,.4);
      n(930,570,.14,.18,"triangle");
    } else if (kind === "tap") {
      if (performance.now()-lastTap<60) return;
      lastTap = performance.now();
      if (slug === "pong" || slug === "simon") return;
      n(root,root*1.4,.075,.085,"triangle");
    } else if (kind === "point" || kind === "win") {
      (kind==="win"?[1,1.25,1.5,2]:[1,1.5]).forEach((k,i)=>n(root*k,root*k,.35,.16,"sine",i*.075));
    } else if (kind === "miss") {
      n(255,92,.29,.18,"triangle");
      n(990,210,.15,.19,"noise");
    } else if (kind === "bounce") {
      n(620,265,.12,.29);
      n(1600,560,.06,.25,"noise");
    } else if (kind === "shift") {
      n(95,310,.33,.18,"sawtooth");
      n(750,3000,.36,.26,"noise");
    } else if (kind === "pop") {
      n(300,45,.17,.35); n(5300,560,.24,.53,"noise");
    } else if (kind === "drop") {
      n(170,70,.2,.32,"triangle"); n(800,240,.2,.18,"noise");
    } else if (kind === "goal") {
      n(700,2100,1.1,.26,"noise"); cue("win");
    } else if (kind === "pump") {
      n(420,2400,.17,.32,"noise"); n(290,700,.11,.1);
    }
  }
  function set(on) {
    bus.setEnabled(on);
    if (on) bus.play(true);
    try { localStorage.setItem("aban-mini-audio",on?"on":"off"); } catch {}
  }
  window.MiniSound={cue,bus,set,select};
  function interact(e) {
    if (e.target.closest?.("#sound,#arenaSound,.arcMenuBtn,.arcadeBox,#miniAudio,a,input,select,textarea")) return;
    if(e.type==="pointerdown")contact={x:e.clientX,y:e.clientY,t:performance.now()};
    if (e.repeat || !bus.enabled) return;
    bus.unlock();bus.play(true);
    if (!arena) cue("tap");
  }
  addEventListener("pointerdown",interact,true);
  addEventListener("keydown",interact,true);
  addEventListener("touchend",e=>{if(bus.ctx?.state!=="running")interact(e)},true);
  if (!arena) document.addEventListener("DOMContentLoaded",()=>{
    const mix=window.MiniMix;
    if(!mix?.finish) return;
    const finish=mix.finish;
    mix.finish=function(winner){
      if(winner)cue("win");
      return finish.apply(this,arguments);
    };
  });
  if (arena || embedded) return;
  document.addEventListener("DOMContentLoaded",()=>{
    const dialog = document.querySelector(".arcadeBox");
    const button = document.createElement("button");
    button.id="miniAudio";button.type="button";
    button.style.cssText="display:block;margin:12px auto 4px;padding:9px 14px;background:#172e4a;color:#fff;border:1px solid #63869b;border-radius:14px;font:600 14px system-ui;min-height:40px";
    function label(){
      button.textContent=bus.enabled?"♫ Musik & Ton an":"♫ Musik & Ton aus";
      button.setAttribute("aria-pressed",String(bus.enabled));
    }
    button.onclick=()=>{set(!bus.enabled);label();cue("point")};
    label();
    if (dialog) dialog.append(button);
  });
})();
