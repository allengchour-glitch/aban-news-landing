// Zweites, persönliches Ziel pro Spiel. Es schreibt nie in den Welt- oder Raumzustand.
// Name, Zielwert, erlaubte Pause in Sekunden, zweiter Farbton, Silhouette.
// Ohne Zeitlimit zählt der Spitzenwert oder eine Folge von Präzisionserfolgen.
(() => {
  "use strict";
  const bahnen = {
    kritzelblitz:["Tintenwirbel",3,45,"6834b6","M0 51Q32 2 43 30T82 30T123 38T180 23T241 26T320 18"],
    versteck:["Beutezug",5,12,"146f88","M0 43H22V22H53V43H68V32H94V16H130V43H164V28H187V15H216V45H230V22H272V33H320"],
    minigolf:["Par-Serie",3,0,"158773","M0 45Q44 23 90 41T195 36Q230 24 252 28V5L273 12L254 18V29Q285 27 320 46"],
    "nexus-wacht":["Abwehrkette",15,4,"892548","M0 46H32V25H40V33H49V25H57V42H101L112 10L124 42H184V24H204V40H232L246 4L261 40H320"],
    menschheit:["Siedlungszeit",5,155,"ad582a","M0 40L41 22L68 37L89 19L119 37H176L196 18L215 35V26L244 8L269 26V37L290 20L320 42"],
    "prisma-rallye":["Torslalom",6,14,"6725ae","M0 46L36 10L72 46L109 23L152 46H174L199 20L225 46L262 4L305 46H320"],
    "tempel-kampagne":["Sonnenpfad",3,100,"ad5426","M0 45H58V33H86V26H103V40H180V32H199V23H215V15H233V6H258V16H276V26H294V36H320"],
    "rift-rush":["Klingensturm",8,0,"672ab4","M0 44L103 12L77 35L156 23L138 42L269 4L228 34L320 16"],
    lebenspfad:["Bilderreise",4,150,"853e8e","M0 43L15 37L12 18L49 11L54 33L117 36L135 26L177 37L219 35L225 5L268 14L262 42L320 30"],
    "neon-flug":["Sternenstaffel",15,0,"2947c7","M0 42L120 29L190 34L249 6L240 22L298 37L242 32L228 46L212 32L124 46"],
    traumhaus:["Richtfest",3,240,"307595","M0 42H28V23L49 9L70 23V39H110V23H130V39H184V27L226 4L264 26V14H278V35L320 43"],
    "wort-des-tages":["In vier",3,0,"196675","M0 48H53V24H78V48H117V19H146V48H183V27H211V48H221V6H259V48H270V18H298V48H320"],
    wortbruecke:["Ohne Tipp",3,0,"4042a6","M0 44Q65 4 119 35H165Q237 -20 310 41H320V52H286Q237 2 185 52H102Q65 19 24 52H0"],
    "neon-park":["Premierenlauf",4,190,"be416a","M0 34Q31 -4 67 31T135 31T206 30T277 22T320 24V32Q291 9 277 30T206 38T135 39T67 39T0 42"],
    "neon-wildnis":["Holzernte",5,35,"307049","M0 47L31 10L55 44L73 22L102 48L132 26L166 47L198 14L218 40L244 2L271 41L291 19L320 47"],
    "neon-dungeon":["Kristallrausch",4,30,"4630a2","M0 45L38 16L49 42L71 31L89 44L191 42L199 17L221 37L244 2L253 36L281 16L273 44L320 34"],
    "neon-zusammen":["Zwillingslicht",3,45,"c25842","M0 41H49L58 9L71 41H194L216 6L232 33L252 6L270 41H320"],
    "neon-survivor":["Feuersturm",24,3,"922235","M0 48L49 9L38 38L95 24L87 44L171 29L154 48Q220 36 234 4L234 30L281 11L263 38L320 27"],
    "neon-racer":["Neonserie",3,0,"3f35ad","M0 38H50V23H73V41H130V35H180L206 15H251L271 29L303 35V46H0"],
    "neon-jump":["Saubere Läufe",3,0,"6639c2","M0 47H45V35H84V21H101V42H159V34H202V24H235V13H271V5H320"],
    "neon-jump-kampagne":["Gipfeltour",3,150,"b53383","M0 38L43 11L92 44L146 22L170 38L197 30L240 5L276 36L299 23L320 41"],
    "neon-realm":["Runenjagd",3,300,"6939b9","M0 44H41L49 20L62 44H171L198 14L215 39L244 1L267 39L283 23L306 44H320"],
    "auto-rennen":["Schaltkette",5,5,"a82c4d","M0 43H40V37H80V31H120V25H160V19H200V13H240V7H280V1H320"],
    "ballon-pump":["Höhenflug",3,28,"9553b5","M0 38Q24 19 49 31Q70 7 108 36Q131 22 148 44Q180 33 201 39Q204 21 218 23Q247 -9 276 26Q299 17 320 38"],
    "drei-gewinnt":["Blitzpartien",3,40,"226090","M0 48L59 16L68 32L109 12L126 46H202L226 27L206 10L220 4L240 19L261 4L271 12L254 28L276 48H320"],
    elfmeter:["Torrausch",4,18,"137c83","M0 32L67 47H187V9H292V42L320 34V54H285V15H194V54H0"],
    "farb-klick":["Farbfluss",7,4,"8538aa","M0 37Q40 6 81 37T162 37T243 29T320 22"],
    "hoch-tief":["Glückssträhne",5,12,"bd4f39","M0 39L40 11L97 43L163 40L202 20L221 28L250 3L270 36L298 19L320 39"],
    "mathe-duell":["Kopfrechnen",6,6,"2b49a4","M0 39H40V12H58V39H112V21H130V40H211V24H236V5H250V24H275V38H250V51H320"],
    maulwurf:["Gartentrubel",10,2,"517337","M0 46Q35 12 70 42Q101 17 127 46H198Q232 -27 271 43Q293 17 320 45"],
    memory:["Paarlauf",4,12,"663eb3","M0 44L64 31L88 44H203L196 13L229 6L239 42L249 7L284 16L276 43H320"],
    pong:["Ballwechsel",4,20,"3939ad","M0 47L90 14L157 41L234 6L293 32L320 15V22L294 39L234 13L157 48L90 21L0 54"],
    "punkte-jagd":["Sternregen",9,2,"a63779","M0 43L94 27L81 42L164 32L173 43L226 26L205 18L232 18L242 1L250 18L278 18L256 30L266 46L320 26"],
    "quiz-buzzer":["Wissenslauf",4,19,"7047b0","M0 45H71V32H120V42H184V34H199Q237 -17 277 34H292V45H320"],
    "reaktions-duell":["Blitzfolge",4,11,"087679","M0 37L75 20L54 36L166 27L245 2L219 22L275 14L226 49L236 32L146 41L117 36L0 50"],
    "schere-stein-papier":["Wurfserie",4,20,"8d3d94","M0 38L35 16L62 44H199L272 4L245 28L296 47L229 34L213 47H0"],
    "schlange-duell":["Futterspur",5,9,"1e7172","M0 41H106V16H221V34H260V6H319V15H270V44H210V25H117V50H0"],
    simon:["Klangmeister",7,0,"503ead","M0 42H45V32H54V42H151V37H159V42H189V21H197V42H213V10H221V42H237V3H245V42H261V17H269V42H285V29H293V42H320"],
    "stapel-turm":["Hoch hinaus",8,5,"8e476b","M0 42H169V34H201V25H213V16H202V6H263V16H278V25H259V34H285V42H320"],
    "tap-duell":["Pulsschlag",600,2,"b5344f","M0 36H66L89 10L111 36H193L211 21L225 36L237 4L249 46L263 23L275 36H320"],
    tauziehen:["Kraftprobe",3,36,"b34251","M0 26Q180 48 230 16V5H254V14L320 4V12L254 22V37L231 29Q126 54 0 33"],
    "vier-gewinnt":["Doppelvier",2,95,"b85136","M0 41H100V32H179V42H204V30H223V20H242V10H261V1H280V41H320"]
  };
  const id=location.pathname.split("/").pop().replace(/\.html$/,"");
  if(!Object.hasOwn(bahnen,id))return;
  const [name,ziel,pause,farbe,form]=bahnen[id];
  const ton="#"+farbe;
  const tage=id==="wortbruecke"||id==="wort-des-tages";
  const spitze=["rift-rush","neon-flug","simon"].includes(id);
  const minimum={"neon-racer":8,"neon-jump":2,minigolf:2}[id]||1;
  let serie=0,zuletzt=-Infinity,profil,rekord=0,datum=0,letzterEffekt=-Infinity,rand;
  const ruhig=matchMedia("(prefers-reduced-motion: reduce)");
  function laden(k){
    if(k===profil)return;
    profil=k;serie=rekord=datum=0;zuletzt=-Infinity;
    try{
      const s=JSON.parse(localStorage.getItem(k));
      if(Number.isSafeInteger(s?.rekord))rekord=s.rekord;
      if(tage&&Number.isInteger(s?.tag)&&Number.isSafeInteger(s?.serie)){datum=s.tag;serie=s.serie;}
    }catch{}
  }
  function tag(){
    const d=new Date();
    return Date.UTC(d.getFullYear(),d.getMonth(),d.getDate())/86400000;
  }
  function aktuell(){
    if(tage)return tag()-datum>1?0:serie;
    return pause&&performance.now()-zuletzt>pause*1000?0:serie;
  }
  function landschaft(z){
    return '<svg aria-hidden="true" viewBox="0 0 320 62" style="display:block;width:100%;height:auto;border-radius:12px;background:linear-gradient(130deg,#111632,'+ton+')">'+
      '<rect width="320" height="62" fill="#101736"/><ellipse cx="240" cy="82" rx="183" ry="79" fill="'+ton+'"/>'+
      '<circle cx="244" cy="24" r="35" fill="'+z.farbe+'" opacity=".13"/><circle cx="244" cy="24" r="21" fill="#ffefbd"/>'+
      '<path d="M72 14h2m21 6h1m34-11h2m57 8h1m112-7h2" stroke="white" stroke-linecap="round" stroke-width="2"/>'+
      '<path d="'+form+'V66H0Z" transform="translate(-80 14)" fill="'+z.farbe+'" opacity=".45"/>'+
      '<path d="'+form+'V66H0Z" fill="#121834" stroke="'+z.farbe+'" stroke-width="1.4" stroke-linejoin="round"/>'+
      '<path d="M0 50Q90 36 178 50T320 48V62H0Z" fill="#080e21"/>'+
      '<g transform="translate(19 12) scale(1.55)"><circle cx="12" cy="12" r="14" fill="#111631"/><path d="'+z.zeichen+'" stroke="'+z.farbe+'" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/></g></svg>';
  }
  function karte(el,z,k){
    laden(k);
    const n=aktuell(), hinweis=tage?"Tage in Folge":spitze?z.aufgabe:minimum===8?"Läufe mit 8+ Resonanzen":id==="neon-jump"?"Ohne Sturz oder alle Münzen":id==="minigolf"?"Par oder besser":z.aufgabe+" · max. "+pause+" s Abstand";
    el.innerHTML=landschaft(z)+'<div style="display:flex;justify-content:space-between;font:800 14px/1.5 system-ui;gap:6px"><span>'+name+' · '+n+'/'+ziel+'</span><span>Rekord '+rekord+'</span></div><div style="font:600 12px/1.35 system-ui">'+hinweis+'</div>';
    if(!ruhig.matches)el.querySelector("svg path:nth-of-type(2)")?.animate?.([{transform:"translate(-52px,14px)"},{transform:"translate(-80px,14px)"}],{duration:850,easing:"ease-out"});
  }
  function effekt(z,n,sieg){
    if(document.hidden||!document.body||ruhig.matches||!document.body.animate)return;
    const jetzt=performance.now();
    if(!sieg&&jetzt-letzterEffekt<1250)return;
    letzterEffekt=jetzt+(sieg?600:0);
    if(!rand){
      rand=document.createElement("div");
      rand.setAttribute("aria-hidden","true");
      rand.style.cssText="position:fixed;left:0;top:26%;width:48px;pointer-events:none;z-index:2147483080";
      rand.attachShadow({mode:"open"});
    }
    const w=rand.shadowRoot;
    const text=sieg?name+" ★":n>ziel?"×"+n:n+"/"+ziel;
    w.innerHTML='<div style="width:'+(sieg?"min(216px,62vw)":"44px")+';font:800 12px/1.6 system-ui;color:white;text-align:center;background:linear-gradient(125deg,'+ton+',#0d1730 85%);border:1px solid '+z.farbe+';border-left:0;border-radius:0 13px 13px 0;padding:3px;box-shadow:0 3px 10px #0003">'+
      (sieg?landschaft(z):'<svg style="display:block;margin:auto" width="20" height="20" viewBox="0 0 24 24"><path d="'+z.zeichen+'" fill="none" stroke="'+z.farbe+'" stroke-linejoin="round" stroke-width="2"/></svg>')+text+'</div>';
    if(!rand.isConnected)(document.fullscreenElement||document.body).append(rand);
    rand.getAnimations().forEach(a=>a.cancel());
    const anim=rand.animate([{opacity:0,transform:"translateX(-40px)"},{opacity:1,transform:"none",offset:.17},{opacity:1,offset:.73},{opacity:0,transform:"translateY(-9px)"}],{duration:sieg?1550:810,fill:"both"});
    anim.onfinish=()=>{if(rand.getAnimations().includes(anim))rand.remove()};
  }
  function punkt(z,k,wert){
    laden(k);
    if(!wert){serie=0;zuletzt=-Infinity;return;}
    const alt=aktuell(),best=rekord;
    if(tage){
      if(datum===tag())return;
      datum=tag();serie=wert>=2?alt+1:0;
    }else if(spitze)serie=wert;
    else if(id==="neon-park")serie=wert===1?1:alt+1;
    else serie=wert<minimum?0:alt+(z.modus==="best"?1:wert);
    zuletzt=performance.now();
    rekord=Math.max(rekord,serie);
    if(tage||rekord>best)try{localStorage.setItem(k,JSON.stringify({rekord,serie,tag:datum}));}catch{}
    if(serie>alt){
      const sieg=alt<ziel&&serie>=ziel;
      if(sieg||serie<=ziel||Math.floor(alt/ziel)<Math.floor(serie/ziel))effekt(z,serie,sieg);
    }
  }
  window.Meisterspur={karte,punkt};
})();
