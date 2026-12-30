import {platznetz} from "./platznetz.mjs?v=db8b1ec98822";
import {neu,person,karte,tick} from "./runde.mjs?v=836dcc651bbb";
import {amOrt,stationen,ausflug,bewegen} from "./strand.mjs?v=d18b5f5ddb66";

const $=id=>document.getElementById(id);
const O=window.AbanOnline,box=$("stadt"),canvas=$("stadtbild"),taste=$("reden");
const app=document.documentElement.classList.contains("arcadeApp");
let stadtOffen=location.hash==="#stadt";
const andere=new Map(),namen=new Map(),tasten=new Set();
const s={...neu(),welt:6,radius:11},feld=karte(6,11,true);
let ich,netz,bild,imBlick=true,vorher=0,anmeldung="",generation=0,pausiert=false;
let ton={},fehler="",bewegung=[0,0],gelernt=false,letzterGruss=0;
const laden=src=>new Promise((ok,fehlt)=>{
  const el=document.createElement("script");
  el.onload=ok;el.onerror=fehlt;el.src=src;document.head.append(el);
});
let technik;
function vorbereiten(){
  return technik??=Promise.all([
    window.Peer||laden("/js/vendor/peerjs.min.js"),
    window.THREE||laden("/js/vendor/three.min.js"),
  ]).then(()=>import("./bild.mjs?v=8ebc63ac7a37"));
}
function look(){
  try{
    const profil=JSON.parse(localStorage.getItem("abanProfile"));
    return JSON.parse(localStorage.getItem("insel3d."+profil.aktiv))||{};
  }catch{return {}}
}
function stil(p,d,farbe){
  const wert=(n,max,alt=0)=>Number.isInteger(n)&&n>=0&&n<=max?n:alt;
  p.farbe=wert(d.farbe,5,farbe%6);
  p.hut=wert(d.hut,4);
  p.stil={haut:wert(d.stil?.haut,3),tier:wert(d.stil?.tier,3),
    schuh:wert(d.stil?.schuh,3),brille:wert(d.stil?.brille,2)};
}
const rund=n=>Math.round(n*100)/100;
function stand(){
  return {x:rund(ich.x),z:rund(ich.z),w:rund(ich.w),tanz:ich.tanz>0,
    farbe:ich.farbe,hut:ich.hut,stil:ich.stil,mikro:!!ton.aktiv,stumm:!!ton.stumm,
    pose:ich.pose?.i,rest:rund(ich.pose?.rest||0),fehler:ich.pose?.fehler||0};
}
function empfang(k,q,d){
  if(![d.x,d.z,d.w].every(Number.isFinite)||Math.abs(d.w)>7||!feld.frei(d.x,d.z))return false;
  let p=andere.get(k);
  if(!p){
    p=person(k,q.name);
    stil(p,d,q.bild);
    if(k<ich.id&&Math.hypot(ich.x-d.x,ich.z-d.z)<.64&&!gelernt)
      Object.assign(ich,freieStelle(ich.x,ich.z));
    andere.set(k,p);
  }
  Object.assign(p,{x:d.x,z:d.z,w:d.w,name:q.name,tanz:d.tanz===true?1:0,
    mikro:d.mikro===true,stumm:d.stumm===true});
  p.pose=Number.isInteger(d.pose)&&d.pose>=0&&amOrt(p)===d.pose&&Number.isFinite(d.rest)&&
    d.rest>=0&&d.rest<=2.5&&Number.isFinite(d.fehler)&&Math.abs(d.fehler)<=1?
    {i:d.pose,rest:d.rest,fehler:d.fehler}:null;
  aktualisieren();
  return true;
}
function weg(k){
  andere.delete(k);ausgewaehlt.delete(k);
  namen.get(k)?.remove();namen.delete(k);
  aktualisieren();
}
function hinweis(t){fehler=t;aktualisieren()}
function audio(z){
  ton=z;
  taste.classList.toggle("an",z.aktiv&&!z.stumm);
  taste.textContent=z.aktiv&&!z.stumm?"Stummschalten":z.aktiv?"Mikro an":"Mitreden";
  $("aus").hidden=!z.aktiv;
  $("hoeren").hidden=!z.blockiert;
  aktualisieren();
}
let listenstand="";
function aktualisieren(){
  $("gruppenleiste").hidden=!sammeln&&andere.size<2;
  $("mehrspieler").hidden=sammeln;
  $("wahlEnde").hidden=$("wahlLos").hidden=!sammeln;
  $("wahlLos").disabled=!ausgewaehlt.size;
  const los="Spiel wählen · "+(ausgewaehlt.size+1)+"/12";
  if($("wahlLos").textContent!==los)$("wahlLos").textContent=los;
  const n=andere.size+1;
  const anzahl="Arcade City · "+n+" hier";
  if($("dabei").textContent!==anzahl)$("dabei").textContent=anzahl;
  box.classList.toggle("mitTon",!!ton.aktiv&&!imBlick);
  const aktiv=[...andere.values()].filter(p=>p.mikro).length;
  const t=fehler||(!netz?"Verbinde mit dem Platz …":ton.blockiert?"Tippe auf Ton starten, um die anderen zu hören.":
    ton.aktiv?"Öffentlich · "+(ton.stumm?"Mikro aus":"Mikro an")+" · "+(ton.verbunden?ton.verbunden+" verbunden":aktiv?"Verbinde Stimmen …":"Nur du im Chat"):
    andere.size?"Figur antippen zum Spielen"+(aktiv?" · "+aktiv+" im Chat":""):!gelernt?"Zum Laufen auf den Boden tippen":"Tippe oben links, um alle zu sehen");
  const info=sammeln&&!fehler?(ausgewaehlt.size===11?"Gruppe voll":"Figuren antippen zum Auswählen oder Entfernen")+(ton.aktiv&&!ton.stumm?" · Mikro an":""):ton.aktiv||fehler||!netz?t:t+" · Mikro aus";
  if($("hilfePlatz").textContent!==info)$("hilfePlatz").textContent=info;
  if(!$("treffListe").open)return;
  const leute=[ich,...andere.values()].filter(Boolean);
  const neu=JSON.stringify(leute.map(p=>[p.id,p.name,p.mikro,p.stumm,sammeln,ausgewaehlt.has(p.id)]));
  if(listenstand===neu)return;
  listenstand=neu;
  $("anwesend").replaceChildren(...leute.map(p=>{
    const zeile=document.createElement("div");
    zeile.append(p===ich?ich.name+" (Du)":p.name);
    if(p!==ich){
      const b=document.createElement("button");
      b.textContent="Hingehen";
      b.onclick=()=>{
        const ziel=freieStelle(p.x,p.z);
        route=[];Object.assign(ich,ziel,{pose:null});$("treffListe").close();
      };
      if(sammeln){
        b.textContent=ausgewaehlt.has(p.id)?"✓ Entfernen":"Auswählen";
        b.disabled=ausgewaehlt.size>=11&&!ausgewaehlt.has(p.id);
        b.onclick=()=>einladen(p.id);
      }
      zeile.append(b);
      if(p.mikro){
        const ton=document.createElement("button"),mix=netz.stimme.mix;
        const malen=()=>ton.textContent=mix.wert(p.id)?"Stumm":"Ton an";
        ton.onclick=()=>{mix.laut(p.id,mix.wert(p.id)?0:1);malen()};
        malen();zeile.append(ton);
      }
    }
    return zeile;
  }));
}
function freieStelle(x,z){
  for(let i=0;i<40;i++){
    const a=i*2.4,r=1.12+i*.085;
    const u=x+Math.cos(a)*r,v=z+Math.sin(a)*r;
    if(feld.frei(u,v)&&![...andere.values()].some(p=>Math.hypot(p.x-u,p.z-v)<.91))return {x:u,z:v};
  }
  return {x:0,z:0};
}
// Die Peer-Wache greift erst nach dem ersten erfolgreichen Kontakt.
let erneut,versuche=0;
function verbinden(nr){
  const aktuell=()=>generation===nr&&netz===verbindung;
  const verbindung=platznetz(O,stand,empfang,weg,audio,t=>{
    if(!aktuell())return;
    if(!t){clearTimeout(erneut);erneut=null;versuche=0;taste.disabled=false}
    hinweis(t);
  },()=>{
    if(!aktuell()||erneut)return;
    hinweis("Stadt offline · Neuer Versuch folgt …");
    taste.disabled=true;
    erneut=setTimeout(wiederholen,Math.min(30000,2000*2**versuche++));
  });
  netz=verbindung;
  function wiederholen(){
    if(!aktuell())return;
    erneut=null;
    if(document.hidden||!navigator.onLine){
      erneut=setTimeout(wiederholen,5000);
      return;
    }
    if(ton.aktiv){hinweis("Stadt offline · Zum Verbinden auflegen");erneut=setTimeout(wiederholen,5000);return}
    verbindung.ende();
    verbinden(nr);
    taste.disabled=false;
    hinweis("Verbinde mit dem Platz …");
  }
}
async function starten(){
  $("stadtLink").hidden=!O?.sichtbar;
  if((app&&!stadtOffen)||!O?.sichtbar||pausiert||document.body.inert){beenden();return}
  const profil=O.spielname+"."+O.spielbild;
  if(profil===anmeldung){netz?.abgleich();return}
  beenden();
  anmeldung=profil;
  const nr=++generation;
  box.hidden=false;
  if(app)gross(true);
  ich=person("aban-city-"+O.stadt,O.spielname);
  stil(ich,look(),O.spielbild);
  ich.x=(parseInt(O.stadt.slice(0,4),16)%3-1)*1.14;
  ich.z=(parseInt(O.stadt.slice(4,8),16)%3-1)*1.09;
  ich.w=0;
  s.spieler=[ich];
  hinweis("");
  try{
    const {grafik}=await vorbereiten();
    if(nr!==generation)return;
    verbinden(nr);
    taste.disabled=false;
    if(!app&&location.hash==="#stadt")gross(true);
    bild??=grafik(canvas,null,true);
    vorher=performance.now();
    requestAnimationFrame(t=>frame(t,nr));
    aktualisieren();
  }catch{
    if(!netz)technik=null;
    hinweis(netz?"3D ist hier nicht verfügbar. Der Sprachchat bleibt nutzbar.":"Stadt nicht erreichbar. Bitte neu laden.");
  }
}
function beenden(){
  if(!anmeldung)return;
  generation++;anmeldung="";
  clearTimeout(erneut);erneut=null;versuche=0;
  netz?.ende();netz=null;ton={};
  taste.disabled=true;
  sammeln=false;ausgewaehlt.clear();
  andere.clear();namen.clear();$("schilder").replaceChildren();
  $("treffListe").close();
  gross(false);box.hidden=true;
  ruhe();
}
const positionen=[],sichtbar=new Set();
function schild(p,x,y){
  let el=namen.get(p.id);
  if(!el){
    el=document.createElement(p===ich?"span":"button");el.className=p===ich?"du":"";
    if(p!==ich){
      el.type="button";
      el.setAttribute("aria-haspopup","dialog");
      el.onclick=()=>einladen(p.id);
    }
    namen.set(p.id,el);$("schilder").append(el);
  }
  const markiert=ausgewaehlt.has(p.id);
  if(p!==ich){
    if(sammeln){
      el.removeAttribute("aria-haspopup");
      el.setAttribute("aria-pressed",String(markiert));
    }else{
      el.setAttribute("aria-haspopup","dialog");
      el.removeAttribute("aria-pressed");
    }
  }
  const text=(markiert?"✓ ":"")+(p.tanz?"👋 ":"")+(p===ich?"Du":p.name)+(p.mikro&&!p.stumm?" 🎙":"");
  if(el.textContent!==text){
    el.textContent=text;
    if(p!==ich)el.setAttribute("aria-label","Mit "+p.name+" spielen");
  }
  el.classList.toggle("aktiv",!!(p.mikro&&!p.stumm&&netz.stimme.mix.redet(p.id)));
  x=Math.max(44,Math.min(canvas.clientWidth-44,x));
  for(const q of positionen)if(Math.abs(q.x-x)<87&&Math.abs(q.y-y)<26)y=q.y-27;
  if(y<70||y>canvas.clientHeight-40)return;
  positionen.push({x,y});sichtbar.add(el);
  el.style.left=x+"px";el.style.top=y+"px";el.hidden=false;
}
function frame(t,nr){
  if(nr!==generation)return;
  requestAnimationFrame(u=>frame(u,nr));
  if(document.hidden||!imBlick){vorher=t;return}
  if(t-vorher<30)return;
  const dt=Math.min(.12,(t-vorher)/1000);vorher=t;
  let dx=bewegung[0]||Number(tasten.has("ArrowRight"))-Number(tasten.has("ArrowLeft"));
  let dz=bewegung[1]||Number(tasten.has("ArrowDown"))-Number(tasten.has("ArrowUp"));
  if(dx||dz)route=[];
  while(route.length){
    const x=route[0].x-ich.x,z=route[0].z-ich.z,l=Math.hypot(x,z);
    if(l<.09){route.shift();continue}
    const norm=Math.max(l,dt*3.12);
    dx=x/norm;dz=z/norm;break;
  }
  if(dx||dz)ich.pose=null;
  const steuer=new Map([[ich.id,[dx,dz]]]);
  s.spieler=[ich];
  for(let rest=dt;rest>0;rest-=.025)tick(s,feld,steuer,Math.min(.025,rest));
  bewegen(s,dt);
  s.spieler.push(...andere.values());
  s.stadtzeit=(Date.now()/1000)%240;
  const i=amOrt(ich);
  const label=i<0?"👋 Winken":ich.pose?ich.pose.rest>0?"In Aktion":i===4?"Runter":"Aufstehen":stationen[i][3];
  if($("winken").textContent!==label)$("winken").textContent=label;
  positionen.length=0;
  sichtbar.clear();
  bild(s,ich.id,t/1000,false,schild,0,0,.43,1,route);
  for(const el of namen.values())if(!sichtbar.has(el))el.hidden=true;
}
// Kürzeste Verbindung über freie Felder. Ein Tipp aufs Gebäude führt zum Rand.
function pfad(ziel){
  const zelle=(x,z,von)=>({x,z,von});
  const start=zelle(Math.round(ich.x),Math.round(ich.z));
  const offen=[start],bekannt=new Set([start.x+","+start.z]);
  let ende=start,beste=Infinity;
  for(const p of offen){
    const d=Math.hypot(p.x-ziel.x,p.z-ziel.z);
    if(d<beste){beste=d;ende=p}
    if(d<.48)break;
    for(const [dx,dz] of [[1,0],[-1,0],[0,1],[0,-1]]){
      const x=p.x+dx,z=p.z+dz,k=x+","+z;
      if(!bekannt.has(k)&&feld.frei(x,z)){
        offen.push(zelle(x,z,p));bekannt.add(k);
      }
    }
  }
  const liste=[];
  for(let p=ende;p;p=p.von)liste.unshift(p);
  if(feld.frei(ziel.x,ziel.z))liste.push(ziel);
  // Zwischenpunkte ohne Hindernisse auslassen.
  function direkt(a,b){
    const n=Math.ceil(Math.hypot(a.x-b.x,a.z-b.z)*12);
    for(let j=1;j<n;j++)if(!feld.frei(a.x+(b.x-a.x)*j/n,a.z+(b.z-a.z)*j/n))return false;
    return true;
  }
  const kurz=[];
  for(let i=0;i<liste.length;i++){
    const von=kurz.at(-1)||ich;
    while(i+1<liste.length&&direkt(von,liste[i+1]))i++;
    kurz.push(liste[i]);
  }
  return kurz;
}
let route=[];
const ausgewaehlt=new Set();
let sammeln=false;
function auswahl(ids){
  ruhe();
  sammeln=!!ids;
  ausgewaehlt.clear();
  for(const id of ids||[])if(andere.has(id))ausgewaehlt.add(id);
  aktualisieren();
}
function spiele(ids){
  const detail={ids,mehr:()=>auswahl(ids),da:id=>andere.has(id)};
  canvas.dispatchEvent(new CustomEvent("stadt-spielen",{detail}));
}
$("mehrspieler").onclick=()=>auswahl([]);
$("wahlEnde").onclick=()=>auswahl(null);
$("wahlLos").onclick=()=>spiele([...ausgewaehlt]);
function einladen(id){
  if(!andere.has(id))return;
  ruhe();
  if(!sammeln)return spiele([id]);
  if(!ausgewaehlt.delete(id)&&ausgewaehlt.size<11)ausgewaehlt.add(id);
  aktualisieren();
}
canvas.onclick=e=>{
  const id=bild?.figurBei(e.clientX,e.clientY);
  if(id)return einladen(id);
  const ziel=bild?.bodenpunkt(e.clientX,e.clientY);
  if(!ziel||!ich)return;
  route=pfad(ziel);
  gelernt=true;
  aktualisieren();
};
const pad=$("laufen");
let finger;
function ziehen(e){
  if(e.pointerId!==finger)return;
  const r=pad.getBoundingClientRect();
  const x=e.clientX-r.left-r.width/2,y=e.clientY-r.top-r.height/2,l=Math.max(21,Math.hypot(x,y));
  bewegung=[x/l,y/l];
  pad.firstElementChild.style.transform="translate("+x/l*19+"px,"+y/l*19+"px)";
  if(!gelernt&&l>21){gelernt=true;aktualisieren()}
}
function ruhe(){
  route=[];finger=null;bewegung=[0,0];tasten.clear();pad.firstElementChild.style.transform="";
}
pad.onpointerdown=e=>{finger=e.pointerId;pad.setPointerCapture(finger);ziehen(e)};
pad.onpointermove=ziehen;
pad.onlostpointercapture=pad.onpointercancel=pad.onpointerup=ruhe;
canvas.onkeydown=e=>{if(e.key.startsWith("Arrow")){e.preventDefault();tasten.add(e.key)}};
canvas.onkeyup=e=>tasten.delete(e.key);
canvas.onblur=ruhe;
$("winken").onclick=()=>{
  if(amOrt(ich)>=0)ausflug(s,ich,{wurf:Math.sin(performance.now()*.003)});
  else if(Date.now()-letzterGruss>1700){ich.tanz=1.65;letzterGruss=Date.now()}
};
taste.onclick=async()=>{
  if(!netz)return;
  taste.disabled=true;
  try{hinweis("");await netz.stimme.mikro()}
  catch{hinweis("Mikrofon im Browser erlauben und noch einmal antippen.")}
  finally{taste.disabled=!netz}
};
$("aus").onclick=()=>netz?.stimme.stop();
$("hoeren").onclick=()=>netz?.stimme.hoeren();
$("dabei").onclick=()=>{listenstand="";$("treffListe").showModal();aktualisieren();ruhe()};
$("schliessen").onclick=()=>$("treffListe").close();
function gross(an){
  if(app&&!an&&anmeldung){
    stadtOffen=false;
    beenden();
    $("appStadt").focus({preventScroll:true});
    return;
  }
  box.classList.toggle("weite",an);
  $("gross").setAttribute("aria-expanded",String(an));
  $("gross").textContent=an?"Verkleinern":"⛶ Größer";
  $("zurListe").hidden=!an;
  ruhe();
}
$("gross").onclick=()=>gross(!box.classList.contains("weite"));
$("zurListe").onclick=()=>{gross(false);if(!app)$("finden").scrollIntoView({block:"center"})};
$("stadtLink").onclick=e=>{
  e.preventDefault();
  if(app){
    if(!O?.sichtbar){$("ich").click();return}
    stadtOffen=true;starten();return;
  }
  if(box.hidden){$("online").scrollIntoView();$("geh").focus();return}
  gross(true);
};
addEventListener("keydown",e=>{if(e.key==="Escape"&&!document.querySelector("dialog[open]"))gross(false)});
new IntersectionObserver(([e])=>{
  imBlick=e.isIntersecting;
  if(!imBlick)ruhe();
  aktualisieren();
}).observe(canvas);
new MutationObserver(starten).observe(document.body,{attributes:true,attributeFilter:["inert"]});
document.addEventListener("visibilitychange",()=>{
  if(document.hidden){ruhe();netz?.stimme.stop()}
  else starten();
});
addEventListener("arcade-leute",starten);
addEventListener("storage",()=>{if(!O?.sichtbar)beenden()});
addEventListener("pagehide",()=>{pausiert=true;beenden()});
addEventListener("pageshow",()=>{pausiert=false;starten()});
starten();
