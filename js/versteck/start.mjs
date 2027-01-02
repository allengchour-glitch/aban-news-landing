import {adresse,anzeigen,raeume} from "./oeffentlich.mjs?v=99fc16a6c057";
import {stock,raum} from "./stockwerke.mjs?v=23";
import {ebene,etage} from "./hotel.mjs?v=20";
import {absprung,amLift} from "./flucht.mjs?v=20";
import {lernweg} from "./einstieg.mjs?v=23";
import {lauf} from "./etagen.mjs?v=14";
import { aufzeichnen, rueckblick } from "./rueckblick.mjs?v=23";
import { plaetze, etagenzug } from "./tarnung.mjs?v=23";
import {reise,kostuem} from "./viertel.mjs?v=13";
import {farbweg} from "./kulisse.mjs?v=23";
import { bezirke, bezirk } from "./werft.mjs?v=8";
import { tonstudio } from "./klang.mjs?v=20";
import { wechsel } from "./wechsel.mjs?v=e91ae4279096";
import {
  neu,
  vorlauf,
  person,
  start,
  aktion,
  tick,
  hafen,
  welten,
  dinge,
  ereignisse,
  karte,
  abstand,
  garten,
  punkte,
} from "./runde.mjs?v=66abb993b8ec";
import { grafik,anprobe } from "./bild.mjs?v=3bb473c53c77";
import { netz, zufall } from "./netz.mjs?v=ff2ef70f7e56";
const $ = (id) => document.getElementById(id),
  dialog = document.querySelector("dialog"),
  ui = $("inhalt");
const duo = window !== parent && new URLSearchParams(location.search).get("duo") === "1";
function lesen(k) {
  try {
    return JSON.parse(localStorage.getItem(k));
  } catch {
    return null;
  }
}
function speichern(k, v) {
  try {
    localStorage.setItem(k, JSON.stringify(v));
  } catch {}
}
const profil = lesen("abanProfile"),
  ich = profil?.liste?.find((p) => p.id === profil.aktiv);
const key = "insel3d." + (ich?.id || "gast"),
  look = lesen(key) || {
    name: ich?.name || "Fuchs " + Math.ceil(Math.random() * 999),
    farbe: 0,
    hut: 0,
    freunde: [],
    haus: 0,
  };
look.name ||= ich?.name||"Fuchs";
look.freunde ||= [];
look.farbe ??= 0;
look.hut ??= 0;
look.haus ??= 0;
const bild = grafik($("welt"),klang),
  steuer = new Map(),
  letzte = new Map(),
  bots = new Map(),
  tasten = new Set(),
  chat = [];
let s = neu(),
  ziele,
  feld = karte(0),
  id = "host",
  host = true,
  modus = "titel",
  code = "",
  netzwerk,
  kanal,
  mikro = false,
  stumm = false,
  ton = look.ton !== false,
  stand = 0,
  toastZeit,
  alt = "",
  joystick = [0, 0],
  aktionZeit = 0,
  letzterChat = 0;
const spieler = (k) => s.spieler.find((p) => p.id === k),
  ichJetzt = () => spieler(id);
const figur = (k) => Object.assign(person(k, look.name, look.farbe, look.hut),{stil:look.stil,titel:look.titel,stern:look.orte?.length===6,laterne:!!look.laterne&&!look.laterneAus});
s.spieler.push(figur(id));
function info(t, ms = 3200) {
  $("toast").textContent = t;
  clearTimeout(toastZeit);
  toastZeit = setTimeout(() => ($("toast").textContent = ""), Math.max(ms, Math.min(8500, t.length*95)));
}
function knopf(t, f, g = false) {
  const b = document.createElement("button");
  b.textContent = t;
  b.onclick = f;
  if (g) b.className = "gold";
  return b;
}
function text(t) {
  const p = document.createElement("p");
  p.textContent = t;
  return p;
}
function reihe(...k) {
  const el = document.createElement("div");
  el.className = "reihe";
  el.append(...k);
  return el;
}
function liste(werte, i, name) {
  const el = document.createElement("select");
  el.setAttribute("aria-label", name);
  werte.forEach((w, j) => el.add(new Option(w, j)));
  el.selectedIndex = i;
  return el;
}
function fenster(t, ...teile) {
  dialog.querySelector("h2").textContent = t;
  const stimme=ui.querySelector("#gruppenstimme");
  ui.replaceChildren(...teile);
  if(stimme)ui.append(stimme);
  ui.scrollTop=dialog.scrollTop=0;
  if (!dialog.open) dialog.showModal();
  ruhe();
}
function ruhe() {
  finger=null;
  kameraFinger=false;
  drehen=zweiter=ursprung=null;
  $("pad").style.transform="";
  joystick = [0, 0];
  tasten.clear();
  $("pad").firstChild.style.transform = "";
  steuer.set(id, [0, 0]);
}
const studio = tonstudio();
function klang(a, e) {
  if (ton && !mix.aktiv) studio.spiele(a, e, ichJetzt());
}
const musik = new Audio();
musik.preload = "none";
window.arcadeRotation(musik, "/audio/arcade/aban-04.mp3");
function musizieren() {
  if (!look.musik || document.hidden || mix.aktiv || !["verstecken", "jagd"].includes(s.phase)) {
    musik.pause();
    return;
  }
  musik.volume = mikro || duo ? 0.055 : s.phase === "jagd" ? 0.19 : 0.12;
  musik.playbackRate = s.phase === "jagd" && s.zeit <= 20 ? 1.16 : 1;
  if (musik.paused) musik.play().catch(() => {});
}
document.addEventListener("pointerup", musizieren);
function bonus(t, art) {
  const el = $("bonus");
  el.textContent = t;
  el.dataset.art = art;
  el.classList.remove("auf");
  void el.offsetWidth;
  el.classList.add("auf");
}
function betreten(m) {
  modus = m;
  $("sicht").hidden = m === "titel";
  $("titel").hidden = m !== "titel";
  $("spiel").hidden = m === "titel";
  dialog.close();
  alt = "";
  stand = 0;
  ruhe();
}
function daten() {
  return { stil:look.stil,name: look.name, farbe: look.farbe, hut: look.hut, haus: look.haus, titel:look.titel,stern:besuche.size===orte.length,laterne:!!look.laterne&&!look.laterneAus,mikro, stumm };
}
function sende(m) {
  if (kanal) {
    if (kanal.status === "connected") kanal.send(m);
  } else netzwerk?.senden(m);
}
function eingabe(a, maske) {
  const ziel = sicht===3 && a==="fang" ? blick+Math.PI : undefined;
  if (host) aktion(s, ichJetzt(), a, feld, ziel, maske, bild.masken);
  else sende({ a, ziel, maske, welt:s.welt, nr:s.nr });
}
function melden() {
  sende({ an: daten() });
}
function einstellen(p, q) {
  p.name = String(q.name || "Gast").slice(0, 16);
  p.farbe = Number.isInteger(q.farbe) && q.farbe >= 0 && q.farbe < 6 ? q.farbe : 0;
  const wert=(k,max)=>Number.isInteger(q.stil?.[k])&&q.stil[k]>=0&&q.stil[k]<=max?q.stil[k]:0;
  p.stil={haut:wert("haut",3),brille:wert("brille",2),schuh:wert("schuh",3),tier:wert("tier",3)};
  p.hut = [0, 1, 2, 3, 4].includes(q.hut) ? q.hut : 0;
  p.haus = [0, 1, 2].includes(q.haus) ? q.haus : 0;
  p.mikro = q.mikro === true;
  p.titel=typeof q.titel==="string"?q.titel.slice(0,18):"";
  p.stern=q.stern===true;
  p.laterne=q.laterne===true;
  p.stumm = q.stumm === true;
}
dialog.addEventListener("close", () => {
  if (!dialog.open) ui.replaceChildren();
});
function zeile(m) {
  chat.push(m);
  if (chat.length > 40) chat.shift();
  if ($("verlauf")) {
    const el = $("verlauf");
    el.append(text(m));
    el.scrollTop = el.scrollHeight;
  } else if (!dialog.open) info(m);
}
const zuletzt=new Set(),blockiert=new Set();
function merken(){
  if(modus!=="gruppe")return;
  const neu=s.spieler.filter(p=>p.id!==id&&p.dabei&&!zuletzt.has(p.name)).map(p=>p.name);
  if(!neu.length)return;
  neu.forEach(n=>zuletzt.add(n));
  look.zuletzt=[...new Set([...neu,...look.zuletzt||[]])].slice(0,12);
  speichern(key,look);
}
function schreiben(p, t) {
  const m = p.name + " · " + t.slice(0, 96);
  if(!blockiert.has(p.id))zeile(m);
  sende({ zeile: m,autor:p.id });
}
import {party} from "./party.mjs?v=4e7aca72140a";
const fest=party({stand:()=>s,ich:()=>id,host:()=>host,netz:()=>netzwerk,start:spielStarten,stop:zurAuswahl,
  zeigen:auswahl,verbinden:einladung,merker,dialog,knopf,text,reihe,fenster});
import {orte} from "./stadt.mjs?v=f9b10c4c9d5f";
const stadtweg=knopf("Stadtplan",()=>stadtmenue(null));
stadtweg.id="stadtweg";stadtweg.hidden=true;
document.body.append(stadtweg);
const besuche=new Set((Array.isArray(look.orte)?look.orte:[]).filter(n=>orte.some(o=>o[2]===n)));
function fortschritt(){
  const p=ichJetzt(),f=s.fest;
  if(!p||modus!=="gruppe")return;
  let neu=false;
  if(f?.phase==="ende"&&f.nr!==look.letzteParty){
    const wert=f.rang.find(q=>q.id===id);
    if(wert){
      look.letzteParty=f.nr;
      look.partys=(look.partys||0)+1;
      look.partybest=Math.max(look.partybest||0,wert.punkte);
      if(wert.punkte>0&&f.rang.every(q=>q.punkte<=wert.punkte))look.siege=(look.siege||0)+1;
      neu=true;
    }
  }
  if(p.best>(look.korb||0)){look.korb=p.best;neu=true}
  const i=p.pose?.i;
  if(s.phase==="platz"&&stationen[i]&&!(look.ferien||[]).includes(i)){
    (look.ferien??=[]).push(i);neu=true;
    if(look.ferien.length===stationen.length){
      look.eiskatze=true;
      info("Eiskatze freigeschaltet! Im Markt kannst du sie mitnehmen.",5000);
    }
  }
  if(neu)speichern(key,look);
}
function passkarte(){
  const pass=window.Sternpass?.sammlung();
  fenster(look.name,anprobe(look.farbe,look.hut,look.stil||{}),
    text("Level "+(pass?.level||1)+" · "+(pass?.xp||0)+" Sterne · "+besuche.size+" von 6 Spielorten"),
    text((look.partys||0)+" Partys · "+(look.siege||0)+" Siege · "+(look.partybest||0)+" Punkte als Bestwert"),
    text("Beste Korbserie · "+(look.korb||0)),
    text(look.eiskatze?"★ Eiskatze verdient":"Für die Eiskatze probiere alle fünf Aktionen am Wasser aus."),
    ...stationen.map(([x,z,name],i)=>text((look.ferien?.includes(i)?"✓ ":"○ ")+name)),
    reihe(knopf("Garderobe",anziehen),knopf("Pokale",pokale)),knopf("Zum Stadtplan",()=>stadtmenue(null)));
}
function pokale(){
  const pass=window.Sternpass?.sammlung();
  if(!pass)return;
  const preise=pass.trophaeen.map(t=>knopf("★ "+t,()=>{
    look.titel=t;speichern(key,look);aktualisieren();
  },look.titel===t));
  function aktualisieren(){
    const p=ichJetzt();
    if(p)p.titel=look.titel;
    if(!host)melden();
    dialog.close();
  }
  fenster("Deine Pokale",text("Level "+pass.level+" · "+pass.xp+" Sterne"),
    text(preise.length?"Wähle deinen Titel für die Stadt.":"Verdiene drei Sterne im selben Spiel für deinen ersten Titel."),
    ...preise,knopf("Ohne Titel",()=>{look.titel="";speichern(key,look);aktualisieren()}),
    knopf("Stadtplan",()=>stadtmenue(null)));
}
function entdecke(){
  if(stadtweg.hidden||dialog.open||s.lauf?.nr<7)return;
  const o=nah();
  if(!o||besuche.has(o[2]))return;
  besuche.add(o[2]);look.orte=[...besuche];speichern(key,look);
  info(besuche.size===orte.length?"Alle Orte gefunden · Stadtstern verdient":o[2]+" entdeckt · "+besuche.size+"/"+orte.length,2200);
  const p=ichJetzt();
  if(p)p.stern=besuche.size===orte.length;
  if(!host)melden();
}
import {starten as staffel,sammeln,ziele as staffelziele} from "./lichtfest.mjs?v=5c4202607626";
const wechsellicht=["Automatisch","Tag","Nacht"];
let ergebnisBis=0,vorschlag,stempel="",uhr=performance.now();
const anfrage=knopf("",()=>{
  const w=vorschlag;
  vorschlag=null;anfrage.hidden=true;
  if(!w||!host||s.mix||s.fest||s.phase!=="platz"||!spieler(w.von)?.dabei)return;
  spielStarten(w.k,s.spieler.filter(p=>p.dabei));
},true);
anfrage.id="stadtanfrage";anfrage.hidden=true;document.body.append(anfrage);
import {stationen,amOrt,ausflug,bewegen as ferientakt} from "./strand.mjs?v=d18b5f5ddb66";
function ferienaktion(m){
  if(host)ausflug(s,ichJetzt(),m);
  else sende({reise:m});
}
function strandplan(){
  const teile=stationen.map(([x,z,name,aktion],i)=>knopf(name+" · "+aktion,()=>{
    ferienaktion({ziel:i});dialog.close();
  }));
  if(host)teile.push(knopf(s.regen?"Regen ausschalten":"Sommerregen",()=>{
    s.regen=!s.regen;s.schnee=false;dialog.close();
  }));
  if(host)teile.push(knopf(s.schnee?"Schnee ausschalten":"Schneefall",()=>{
    s.schnee=!s.schnee;s.regen=false;dialog.close();
  }));
  fenster("Am Wasser",text("Wähle einen Ort. Auf dem Platz erscheint dann die passende Aktion."),...teile,knopf("Profil & Belohnungen",passkarte),
    knopf("Zum Stadtplan",()=>stadtmenue(null)));
}
const kraft=()=>Math.sin(performance.now()*.003);
const spass=knopf("",()=>ferienaktion({wurf:kraft()}),true);
spass.id="ferien";spass.hidden=true;document.body.append(spass);
const balken=document.createElement("span"),punkt=document.createElement("b");
balken.append(punkt);
function angebot(){
  const p=ichJetzt(),i=amOrt(p);
  spass.hidden=stadtweg.hidden||i<0||s.lauf?.nr<7;
  if(spass.hidden)return;
  const t=p.pose?.rest>0?i===1?(p.pose.treffer?"Treffer ×"+p.korb:"Knapp daneben"):"Juhu!":
    p.pose?i===4?"Nach unten":"Aufstehen":stationen[i][3];
  const stand=i+t;
  if(spass.dataset.stand!==stand){
    spass.dataset.stand=stand;
    spass.replaceChildren(t);
    if(i===1&&!p.pose)spass.append(balken);
  }
  if(i===1&&!p.pose)punkt.style.left=50+kraft()*47+"%";
}
function stadttakt(){
  const jetzt=performance.now(),dt=jetzt-uhr;uhr=jetzt;
  if(modus!=="gruppe"||s.phase!=="platz"||s.haus||s.mix||s.fest){
    anfrage.hidden=true;vorschlag=null;
    return;
  }
  if(host){
    s.stadtzeit=((s.stadtzeit??65)+Math.min(500,dt)/1000)%240;
    if(!document.hidden)sammeln(s.lauf,s.spieler,dt);
    if(vorschlag&&(jetzt>vorschlag.bis||!spieler(vorschlag.von)?.dabei))vorschlag=null;
    anfrage.hidden=!vorschlag;
  }
}
const dauer=ms=>(ms/1000).toFixed(1).replace(".",",")+" s";
function laufAnzeige(){
  const q=s.lauf,p=ichJetzt();
  if(!p||!q||!Array.isArray(q.weg))return "";
  const marke=q.id+"-"+q.nr;
  const ziel=staffelziele[q.weg[q.nr]];
  const fertig=!ziel;
  if(stempel!==marke){
    stempel=marke;if(fertig)ergebnisBis=performance.now()+6500;
    if(q.nr)klang(fertig?"sieg":"gold");
    if(fertig&&q.beitrag.includes(id)){
      const art=q.beitrag.length>1?"teamzeit":"solozeit";
      const rekord=!look[art]||q.zeit<look[art];
      if(rekord)look[art]=q.zeit;
      look.laterne=true;speichern(key,look);
      if(host)p.laterne=!look.laterneAus;else melden();
      info((rekord?"Bestzeit · ":"Ziel · ")+dauer(q.zeit)+" · Laterne verdient",4200);
    }
  }
  if(fertig)return performance.now()>ergebnisBis?"":"★ Ziel · "+dauer(q.zeit);
  const [x,z,name]=ziel;
  const winkel=Math.atan2(z-p.z,x-p.x)+(sicht===3?blick:0);
  const pfeil=["→","↘","↓","↙","←","↖","↑","↗"][(Math.round(winkel*4/Math.PI)+8)%8];
  if(q.zuletzt===id&&s.spieler.filter(p=>p.dabei).length>1)return "Team dran · "+name+" "+pfeil;
  return "★ "+q.nr+"/7 · "+name+" "+pfeil;
}
function staffelmenue(){
  const aktiv=s.lauf?.nr<7;
  const teile=[text("Lauft zu den goldenen Sternen. Wechselt euch beim Einsammeln ab. Allein kannst du die ganze Strecke üben.")];
  if(s.lauf)teile.push(text(s.lauf.nr+"/7 Sterne · "+dauer(s.lauf.zeit)));
  if(look.teamzeit)teile.push(text("Teamrekord · "+dauer(look.teamzeit)));
  if(look.solozeit)teile.push(text("Solorekord · "+dauer(look.solozeit)));
  if(host){
    teile.push(aktiv?knopf("Staffel beenden",()=>{delete s.lauf;dialog.close()}):
      knopf(s.lauf?"Noch eine Runde":"Staffel starten",()=>{
        s.lauf=staffel();dialog.close();
      },true));
  }else if(!aktiv)teile.push(text("Die Spielleitung startet die Staffel."));
  teile.push(knopf("Stadtplan",()=>stadtmenue(null)),knopf("Zurück zum Platz",()=>dialog.close()));
  fenster("Sternenstaffel",...teile);
}
function besuchen(){
  platz({name:look.name,stil:look.haus||0,plan:look.plan||0,deko:look.deko||0});
}
function einrichtung(){
  const farbe=liste(["Sonnenloft","Rosensuite","Meeresblick"],look.haus||0,"Wohnstil");
  const seite=liste(["Lounge links","Lounge rechts"],look.plan||0,"Grundriss");
  const deko=liste(["Blumen","Plattenspieler","Bücher"],look.deko||0,"Tischdeko");
  fenster("Wohnung einrichten",text("Wohnstil"),farbe,text("Grundriss"),seite,text("Tischdeko"),deko,
    knopf("Speichern & gemeinsam besuchen",()=>{
      Object.assign(look,{haus:farbe.selectedIndex,plan:seite.selectedIndex,deko:deko.selectedIndex});
      speichern(key,look);besuchen();
    },true),knopf("Zurück",markt));
}
function markt(){
  const l=knopf("Licht · "+(s.licht||wechsellicht[0]),()=>{
    s.licht=wechsellicht[(wechsellicht.indexOf(s.licht||wechsellicht[0])+1)%3];
    l.textContent="Licht · "+s.licht;
  });
  const teile=[knopf("Meine Profilkarte",passkarte,true),reihe(knopf("Garderobe",anziehen),knopf("Pokale",pokale))];
  if(host)teile.push(l,knopf("Wohnung einrichten",einrichtung),knopf("Meine Wohnung besuchen",besuchen));
  if(look.laterne)teile.push(knopf(look.laterneAus?"Laterne anlegen":"Laterne ablegen",()=>{
    look.laterneAus=!look.laterneAus;speichern(key,look);
    if(host)einstellen(ichJetzt(),daten());else melden();dialog.close();
  }));
  else teile.push(text("Laufe die Sternenstaffel für eine Begleitlaterne."));
  fenster("Am Markt",...teile,knopf("Zurück zum Platz",()=>dialog.close()));
}
function nah(){
  const p=ichJetzt();
  return p&&orte.find(([x,z])=>Math.hypot(p.x-x,p.z-z)<2.7);
}
function spielorte(ort){
  const keys=ort[4].slice();
  if(ort[2]==="Arcade")keys.push(...window.MixCatalog.map(m=>m.s));
  if(ort[2]==="Arena")keys.push("wacht");
  if(ort[2]==="Airport")keys.push("jump");
  return [...new Set(keys)].filter(k=>window.KoopRaum.titel(k));
}
function spielknopf(k){
  return knopf(window.KoopRaum.titel(k),()=>{
    if(!host){
      sende({wunsch:k});dialog.close();info("Spiel vorgeschlagen");return;
    }
    const da=s.spieler.filter(p=>p.dabei);
    if(da.length<2)return teilen();
    schnell=false;s.gruppenspiel=k;
    spielStarten(k,da);
  });
}
function stadtmenue(ort){
  if(!ort){
    const suche=document.createElement("input");
    suche.type="search";suche.placeholder="Spiel oder Viertel suchen";
    suche.setAttribute("aria-label",suche.placeholder);
    const plan=document.createElement("div"),treffer=document.createElement("div");
    plan.className="stadtplan";treffer.className="stadttreffer";
    const hier=nah();
    for(const o of orte){
      const ziel=knopf((besuche.has(o[2])?"✓ ":"")+o[2]+" · "+(o[0]<0?"West":"Ost"),()=>stadtmenue(o));
      ziel.style.setProperty("--ort","#"+o[3].toString(16));
      if(hier===o)ziel.className="hier";
      plan.append(ziel);
    }
    const normal=t=>t.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9ß]/g,"");
    const hinweis=text("Zu Fuß entdeckt · "+besuche.size+"/6");
    const aktionen=reihe(knopf("Sternenstaffel",staffelmenue,true),knopf("Markt",markt));
    aktionen.classList.add("stadtziele");
    const strand=knopf("Strand, Café & Sport",strandplan);
    strand.disabled=s.lauf?.nr<7;
    const unten=reihe(...(host?[knopf("Party starten",()=>fest.neu(5))]:[]),...(s.geschlossen?[]:[knopf("Einladen",teilen)]));
    suche.oninput=()=>{
      const wort=normal(suche.value);
      for(const el of [plan,hinweis,aktionen,strand,unten])el.hidden=!!wort;
      treffer.replaceChildren();ui.scrollTop=0;
      if(!wort)return;
      const keys=new Set();
      for(const o of orte)for(const k of spielorte(o)){
        if([o[2],k,window.KoopRaum.titel(k)].some(t=>normal(t).includes(wort)))keys.add(k);
      }
      if(!keys.size)treffer.append(text("Kein Treffer. Probiere Golf oder Arcade."));
      else treffer.append(text(host?"Spiel wählen und gemeinsam starten":"Spiel antippen, um es vorzuschlagen"),...[...keys].map(spielknopf));
    };
    fenster("Arcade City",suche,treffer,aktionen,strand,hinweis,plan,unten,...merker(),knopf("Zurück zum Platz",()=>dialog.close()));
    return;
  }
  const liste=spielorte(ort).map(spielknopf);
  fenster(ort[2],text(host?"Spiel für eure Gruppe starten":"Der Gruppe ein Spiel vorschlagen"),
    knopf("Alle Orte",()=>stadtmenue(null)),...liste,knopf("Zurück zum Platz",()=>dialog.close()));
}
setInterval(()=>{
  stadttakt();
  fortschritt();
  stadtweg.hidden=modus!=="gruppe"||!!s.fest||!!s.mix||!!s.haus||s.phase!=="platz"||!ichJetzt();
  if(!stadtweg.hidden){
    const name=laufAnzeige()||(nah()?"Plan · "+nah()[2]:"Stadtplan");
    if(stadtweg.textContent!==name)stadtweg.textContent=name;
    entdecke();
  }
},300);
function zurAuswahl(){
  s.mix=null;
  mix.anzeigen(null);
  ruhe();
  alt="";
  if(host && s.fest)fest.ende();
  else if(host && modus==="gruppe")auswahl();
}
const mix=wechsel(()=>host,()=>id,()=>netzwerk,zurAuswahl,m=>info(m,4500));
function paarVerlassen(von){
  const i=s.mix?.paar.indexOf(von)??-1;
  if(i<0)return;
  if(s.mix.alle){
    // Bei einem Abgang bleiben die anderen in ihrer Runde.
    s.mix.paar[i]=null;
    if(s.mix.paar.filter(Boolean).length<2)return zurAuswahl();
    return;
  }
  if(s.mix.tische){
    const tisch=s.mix.tische.find(t=>t.ids.includes(von));
    if(tisch.ids[0]==="host" && (von==="host" || tisch.ids.filter(Boolean).length<=2))return zurAuswahl();
    const bleibt=tisch.ids[0]!==von && tisch.ids.filter(Boolean).length>2;
    for(const id of tisch.ids)if(id && (!bleibt || id===von))s.mix.paar[s.mix.paar.indexOf(id)]=null;
    if(bleibt)tisch.ids[tisch.ids.indexOf(von)]=null;
    else tisch.ids=[];
    return;
  }
  if(i<2)return zurAuswahl();
  // Die anderen Paare behalten die laufende Runde.
  s.mix.paar[i]=s.mix.paar[i^1]=null;
}
function nachruecken(von){
  const m=s.mix;
  if(!m || m.alle || m.paar.includes(von))return;
  const frei=s.spieler.find(p=>p.dabei&&p.id!==von&&!m.paar.includes(p.id));
  if(frei){
    if(m.tische)m.tische.push({code:window.KoopRaum.tischcode(m.key),ids:[frei.id,von]});
    m.paar.push(frei.id,von);
  }
}
function spielStarten(key,da){
  for(const p of da)p.pose=null;
  dialog.close();
  ruhe();
  const ids=da.map(p=>p.id);
  if(ids.length>2 && !s.fest && !window.KoopRaum.vierer(key)){
    s.mix={key,id:Date.now(),alle:true,paar:ids,namen:da.map(p=>p.name)};
    mix.anzeigen(s.mix);
    return;
  }
  const tische=window.KoopRaum.tische(key,ids);
  s.mix={key,id:Date.now(),tische,paar:tische?ids:ids.slice(0,ids.length-ids.length%2)};
  mix.anzeigen(s.mix);
}
import {tribuene} from "./tribuene.mjs?v=1c1a1765ef5d";
const live=tribuene(()=>s,()=>netzwerk,()=>host,()=>id);
let gastKarte,gastWartet;
function empfang(von, m) {
  if (!m || typeof m !== "object") return;
  if (!host) {
    if(m.live){live.sehen(m);return}
    if(m.folge&&netzwerk){folgen(m);return}
    if (m.entfernt) {netzwerk.ende();location.replace("/spiele");return}
    if (m.voll) {
      netzwerk.ende();
      netzwerk = null;
      fenster("Gruppe voll",knopf("Zu den Gruppen",()=>location.replace("/spiele"),true));
      return;
    }
    if (m.spiel) {
      mix.lesen(m);
      return;
    }
    if (m.zeile) {
      if(blockiert.has(m.autor))return;
      zeile(String(m.zeile).slice(0, 120));
      return;
    }
    if (!m.stand || !Array.isArray(m.stand.spieler) || m.stand.spieler.length > 12 || !welten[m.stand.welt])
      return;
    // Auch der Gast braucht den aktuellen Grundriss für Lift, Sprünge und Ton.
    if(m.stand.phase==="jagd" || m.stand.phase==="verstecken"){
      const {welt,radius,planNr}=m.stand;
      if(![11,14,17].includes(radius))return;
      const plan=[welt,radius,planNr].join("/");
      if(gastKarte!==plan){
        feld=karte(welt,radius,false,planNr);
        gastKarte=plan;
        alt="";
      }
    }else gastKarte=null;
    const vorher = s.phase;
    if(s.fest&&!m.stand.fest&&dialog.open)dialog.close();
    s = m.stand;
    if (!ichJetzt()) {
      melden();
      return;
    }
    if(netzwerk){
      if(!s.mix && gastWartet){gastWartet=null;dialog.close()}
      const vorherAktiv=mix.aktiv;
      mix.anzeigen(s.mix);
      if(mix.aktiv && !vorherAktiv)dialog.close();
      if(s.mix && !mix.aktiv && !vorherAktiv && !s.mix.paar.includes(id) && gastWartet!==s.mix.id){
        gastWartet=s.mix.id;
        fenster(window.KoopRaum.titel(s.mix.key),live.platz(),text("Du bist in der Gruppe. Die Runde läuft schon. Du spielst ab der nächsten Runde mit."),
          knopf("Andere Spiele",()=>location.replace("/spiele")));
      }
    }
    if (vorher !== s.phase) {
      dialog.close();
      ruhe();
      alt = "";
    }
    return;
  }
  let p = spieler(von);
  if (m.an && typeof m.an === "object") {
    if (!p) {
      if(s.phase==="platz" && s.spieler.length>=12)
        s.spieler=s.spieler.filter(q=>q.dabei);
      if (s.spieler.length >= 12) {
        netzwerk?.an(von, { voll: true });
        return;
      }
      p = person(von, "Gast");
      p.aus = s.phase === "jagd";
      if (s.phase === "verstecken") p.form = welten[s.welt][5][s.spieler.length % 4];
      const index = s.spieler.length;
      if (s.phase === "platz") {
        p.x = [0,-1.6,1.6,-.84,.84][index % 5];
        p.z = [0,5,-5][Math.floor(index / 5)]+(index%5>=3?1.45:0);
      } else [p.x, p.z] = punkte[index];
      s.spieler.push(p);
      info(String(m.an.name).slice(0, 16) + " ist da");
      alt = "";
    }
    const neuDabei=!p.dabei || !p.gemeldet;
    einstellen(p, m.an);
    p.gemeldet=true;
    p.dabei = true;
    if(neuDabei && !s.fest)nachruecken(von);
    gruppenstatus?.();
    return;
  }
  if (!p || !p.dabei) return;
  if(typeof m.meldung==="string"&&spieler(m.meldung)?.dabei&&Date.now()-(letzte.get(von)||0)>10000){
    letzte.set(von,Date.now());
    const nachricht=p.name+" meldet "+spieler(m.meldung).name;
    info(nachricht,6000);zeile(nachricht);
    return;
  }
  if(m.reise){ausflug(s,p,m.reise);return}
  if(m.party)return fest.lesen(von,m.party);
  if(!s.mix&&!s.fest&&s.phase==="platz"&&typeof m.wunsch==="string"&&window.KoopRaum.titel(m.wunsch)&&Date.now()-(letzte.get(von)||0)>2000){
    letzte.set(von,Date.now());
    if(m.wunsch==="versteck"||!window.KoopRaum.spiele.some(g=>g.key===m.wunsch))return;
    vorschlag={von,k:m.wunsch,bis:performance.now()+18000};
    anfrage.textContent=p.name+" · "+window.KoopRaum.titel(m.wunsch)+" starten";
    if(dialog.open)info(p.name+" schlägt "+window.KoopRaum.titel(m.wunsch)+" vor");
    return;
  }
  if (s.mix && s.mix.paar.includes(von)) {
    if (m.ende === s.mix.id) {
      paarVerlassen(von);
    } else if (m.spiel === s.mix.id) mix.weiter(von, m);
    return;
  }
  if (Array.isArray(m.v) && m.v.length === 2 && m.v.every((x) => Number.isFinite(x) && Math.abs(x) <= 1))
    steuer.set(von, m.v);
  if (typeof m.a === "string" && (m.maske===undefined || (m.welt===s.welt && m.nr===s.nr)))
    aktion(s, p, m.a, feld, m.ziel, m.maske, bild.masken);
  if (typeof m.chat === "string" && Date.now() - (letzte.get(von) || 0) > 850) {
    letzte.set(von, Date.now());
    schreiben(p, m.chat);
  }
}
function abgang(k) {
  const p = spieler(k);
  if (!p) return;
  p.dabei = false;
  paarVerlassen(k);
  gruppenstatus?.();
  p.mikro = false;
  steuer.delete(k);
  info(p.name + " hat die Verbindung verloren");
  setTimeout(() => {
    if (!p.dabei && spieler(k) === p) {
      s.spieler = s.spieler.filter((q) => q !== p);
      letzte.delete(k);
    }
  }, 60000);
}
function ort(n, platz=false) {
  gastKarte=null;
  s.welt = n;
  feld = karte(n, s.radius || 11, platz,platz&&s.haus?(s.haus.plan===1?-2:-1):platz?0:s.planNr);
  alt = "";
}
function platz(haus = null) {
  dialog.close();
  s.phase = "platz";
  for(const p of s.spieler)p.pose=null;
  delete s.lauf;
  s.gruppenspiel="versteck";
  s.sucher = null;
  s.radius = 11;
  s.geld = [];
  s.kopien = [];
  s.schalen = [];
  s.torte = null;
  s.einsatz = 0;
  s.haus = haus;
  s.effekte = [];
  ort(haus ? 0 : 6,true);
  s.spieler.forEach((p, i) =>
    Object.assign(p, {
      og:0,x: [0,-1.6,1.6,-.84,.84][i % 5],
      z: [0,5,-5][Math.floor(i / 5)]+(i%5>=3?1.45:0),
      aus: false,
      form: 0,
      schutz: 0,
      scan: 0,
      ente: 0,
      rutsch: 0,
      schreck: 0,
      spur: 0,
      boost: 0,
      cd: {},
    }),
  );
  ruhe();
}
let gruppenstatus, gruppenwahl, offen=false;
let stadtStart=null;
let gelistet,abmelden,startspiel="versteck",schnell=false;
function alleinImRaum(){
  return schnell && host && !s.mix && s.phase==="platz" && s.spieler.filter(p=>p.dabei).length===1;
}
// Bei gleichzeitigem Start unabhängig von der Reihenfolge nur zum kleineren Raum wechseln.
async function zusammenlegen(){
  if(!alleinImRaum() || !gelistet)return;
  try{
    const liste=await raeume();
    if(!alleinImRaum())return;
    const ziel=liste.filter(g=>g.spiel===s.gruppenspiel && g.phase==="platz" &&
      g.namen.length===1 && g.id<code.slice(6)).sort((a,b)=>a.id.localeCompare(b.id,"en"))[0];
    if(!ziel)return;
    schnell=false;
    abmelden?.();
    netzwerk?.ende();
    gruppenwahl=gruppenstatus=null;
    offen=false;
    gruppe("offen-"+ziel.id);
  }catch{}
}

async function oeffentlich(){
  $("oeffentlich").disabled=true;
  const key=zufall();
  try{gruppe(null,{key,code:await adresse(key)})}
  finally{$("oeffentlich").disabled=false}
}
function merker(){
  const g=window.ArcadeGruppen;
  if(!g||!code||code.startsWith("offen-")||s.geschlossen||!netzwerk)return [];
  const schon=()=>g.liste().some(x=>x.code===code);
  const titel=()=>schon()?"Gruppe vergessen":"Gruppe merken";
  const b=knopf(titel(),()=>{
    if(schon()){
      if(!confirm("Gruppe nur auf diesem Gerät vergessen?"))return;
      if(!g.vergessen(code))return info("Speicher nicht verfügbar.");
    }else if(!g.merken(code,host,s.gruppenname||((s.spieler.find(p=>p.id==="host")?.name||"Arcade")+" · Gruppe"),s.logo))return info("Speicher nicht verfügbar.");
    b.textContent=titel();info(schon()?"Unter Freunde gespeichert":"Auf diesem Gerät entfernt");
  });
  return [b];
}
function gruppe(raum,angebot) {
  host = !raum;
  code = raum || angebot?.code || zufall();
  if(code.startsWith("offen-") && ich?.name) look.name=ich.name.slice(0,16);
  id = host ? "host" : "wartet";
  s = neu();
  if (host) s.spieler.push(figur(id));
  document.body.setAttribute("data-online-gruppe","");
  betreten("gruppe");
  platz();
  s.gruppenspiel=startspiel;
  if(schnell&&angebot?.key)s.tribuene=true;
  if(!schnell)document.title="Arcade City · Aban Arcade";
  if(schnell)document.title=window.KoopRaum.titel(startspiel)+" · Öffentliche Gruppe";
  if(angebot?.kreis){
    s.gruppenname=angebot.kreis.name;
    s.logo=angebot.kreis.logo;
  }
  if(host) auswahl();
  else {
    info("Öffne Treffpunkt …",12000);
    if(code.startsWith("offen-"))setTimeout(()=>{
      if(!ichJetzt() && netzwerk){
        netzwerk.ende();
        netzwerk=null;
        fenster("Gruppe nicht erreichbar",knopf("Zu den Gruppen",()=>location.replace("/spiele"),true));
      }
    },18000);
  }
  netzwerk = netz(code, host, empfang, abgang, (m) => {
    if (m === "bereit") {
      offen=true;
      if(angebot?.neu&&!window.ArcadeGruppen?.merken(code,true,s.gruppenname,s.logo))info("Gruppe nur für diese Sitzung");
      if(schnell){
        const timer=setInterval(()=>{if(schnell)zusammenlegen();else clearInterval(timer)},8000);
      }
      if(angebot?.key)abmelden=anzeigen(angebot.key,()=>s,ok=>{
        gelistet=ok;
        gruppenstatus?.();
      });
      gruppenstatus?.();
    } else if (m === "da") {
      id = netzwerk.id;
      melden();
      info("Verbunden");
    } else if(host && !offen){
      fenster("Verbindung fehlt",text(m),knopf("Zum Start",()=>location.replace("/versteck"),true));
    } else info(m, 7000);
  }, sprachleiste());
}
function einladung() {
  const link = location.origin + "/versteck#" + code;
  const feld = document.createElement("input");
  feld.readOnly = true;
  feld.value = link;
  feld.setAttribute("aria-label", "Einladungslink");
  feld.onclick = () => feld.select();
  const kopie = knopf("Link kopieren", async () => {
    try {
      await navigator.clipboard.writeText(link);
      kopie.textContent = "Kopiert ✓";
    } catch {
      feld.hidden=false;
      feld.select();
      kopie.textContent = "Link markieren und kopieren";
    }
  });
  const senden=navigator.share ? knopf("Einladen",async()=>{
    try {
      await navigator.share({title:s.fest?"Aban Party":"Arcade City",url:link});
    } catch(e){
      if(e.name!=="AbortError")feld.hidden=false;
    }
  },true) : null;
  return {feld,kopie,senden};
}
function teilen() {
  const {feld,kopie,senden}=einladung();
  fenster(
    "Freunde einladen",
    text("Bis zu 12 Personen. Wer den Link hat, kann beitreten. Lass als Gastgeber den Raum geöffnet."),
    feld,
    kopie,
    ...(senden?[senden]:[]),
    knopf("Zum Stadtplatz", () => dialog.close()),
  );
}
window.KoopStart = (w) => {
  kanal = w;
  host = w.role === "host";
  id = host ? "host" : w.namen ? "gast"+w.platz : "gast";
  if(w.namen)window.TischZahl=()=>s?.spieler.filter(p=>p.dabei).length||0;
  s = neu();
  if (host) s.spieler.push(figur(id));
  if (host) einstellen(ichJetzt(), daten());
  betreten("duo");
  platz();
  w.onMessage(m=>{
    const von=host?(w.namen?"gast"+m._von:"gast"):"host";
    if(host&&w.namen&&m.t==="__weg")return abgang(von);
    empfang(von,m);
  });
  w.onStatus((st) => {
    if (st === "connected") {
      if (!host) melden();
      info("Verbunden");
    } else {
      ruhe();
      info("Verbinde erneut …");
    }
  });
  if (!host) melden();
};
function anziehen() {
  const name = document.createElement("input");
  name.value = look.name;
  name.maxLength = 16;
  name.setAttribute("aria-label", "Spielname");
  const farbe = liste(["Türkis", "Koralle", "Flieder", "Honig", "Limette", "Himbeere"], look.farbe, "Kleidung"),
    hut = liste(["Schirmmütze", "Hasenohren", "Krone","Katzenohren","Locken"], look.hut, "Kopfschmuck");
  const haus = liste(["Sonnenloft", "Rosensuite", "Meeresblick"], look.haus, "Wohnung");
  const stil={haut:0,brille:0,schuh:0,tier:0,...look.stil};
  const optionen={
    haut:["Visier","Karamell","Kakao","Pfirsich"],
    brille:["Ohne Brille","Goldbrille","Sonnenbrille"],
    schuh:["Nachtblau","Rot","Gold","Weiss"],
    tier:["Kein Tier","Fuchs","Hase","Eiskatze"]
  };
  const zeichnen=()=>anprobe(farbe.selectedIndex,hut.selectedIndex,stil);
  const etikett=(titel,el)=>{
    const l=document.createElement("label");l.append(titel,el);return l;
  };
  farbe.onchange=hut.onchange=zeichnen;
  const raster=document.createElement("div");raster.className="lookwahl";
  raster.append(etikett("Anzug",farbe),etikett("Frisur & Hut",hut));
  Object.keys(optionen).forEach((k,i)=>{
    const titel=["Gesicht","Brille","Schuhe","Begleiter"][i],el=liste(optionen[k],stil[k],titel);
    if(k==="tier"&&!look.eiskatze){
      el.options[3].text="🔒 Eiskatze";el.options[3].disabled=true;
    }
    el.onchange=()=>{stil[k]=el.selectedIndex;zeichnen()};
    raster.append(etikett(titel,el));
  });
  fenster(
    "Mein Look",zeichnen(),name,raster,etikett("Wohnung",haus),
    knopf(
      "Speichern",
      () => {
        Object.assign(look, {
          stil,name: name.value.trim() || look.name,
          farbe: farbe.selectedIndex,
          hut: hut.selectedIndex,
          haus: haus.selectedIndex,
        });
        speichern(key, look);
        if (host) einstellen(ichJetzt(), daten());
        else melden();
        dialog.close();
      },
      true,
    ),
  );
}
function auswahl(solo = false) {
  const gruppenstart=!solo && host && modus==="gruppe" && s.phase==="platz";
  if(gruppenstart && gruppenwahl){
    gruppenwahl();
    return;
  }
  const welt = liste(
    welten.map((w) => w[0] + " · " + w[6]),
    solo || s.phase === "platz" ? (look.welt ?? 4) : s.welt,
    "Schauplatz",
  );
  const art = liste(["Eine Runde", "Turnier · 3 Runden", "Liga · 5 Runden"], 0, "Spiellänge");
  const grad = liste(["Einfach", "Knifflig", "Profi"], look.grad ?? 0, "Schwierigkeit");
  const radius = liste(["Groß · 23 × 23", "XL · 29 × 29", "Riesig · 35 × 35"], look.groesse ?? 0, "Größe");
  const wahl = liste(["Party · Enten, Torten & Bananen", "Klassisch"], look.party===false || (look.party==null && !grad.selectedIndex) ? 1 : 0, "Regeln");
  const zahl = liste(["2 Gegner", "4 Gegner", "7 Gegner", "11 Gegner"], grad.selectedIndex?1:0, "Computergegner");
  const tipp = text("");
  const panorama = document.createElement("div"),
    titel = document.createElement("strong"),
    nummer = document.createElement("span");
  panorama.className = "ortskarte";
  panorama.append(nummer, titel, welt);
  for(const d of [-1,1]){
    const taste=knopf(d<0?"‹":"›",()=>{
      welt.selectedIndex=(welt.selectedIndex+d+welten.length)%welten.length;
      vorschau();
    });
    taste.setAttribute("aria-label",d<0?"Vorherige Karte":"Nächste Karte");
    taste.style.right=d<0?"54px":"7px";
    panorama.append(taste);
  }
  const regeln = document.createElement("details"),
    kopf = document.createElement("summary");
  kopf.textContent = "Rundenzahl und Spielmodus";
  regeln.append(kopf, wahl, art);

  const rolle = liste(["Ich suche", "Ich verstecke mich"], 0, "Rolle");
  let ansicht=0;
  const etage=knopf("",()=>{
    ansicht=(ansicht+1)%3;
    zeigeEtage(welt.selectedIndex);
  });
  etage.className="etagenbild";
  panorama.append(etage);
  function zeigeEtage(i){
    const zusatz=ansicht?"-"+ansicht:"";
    panorama.style.setProperty("--ort","url(/js/versteck/orte/ort"+i+zusatz+".webp?v="+(i===4?20:23)+")");
    etage.hidden=i===4;
    etage.textContent=["EG","OG","UG"][ansicht]+" · "+stock(i,ansicht).name+" ›";
    etage.setAttribute("aria-label","Etagenvorschau wechseln, aktuell "+etage.textContent.slice(0,-2));
  }
  function vorschau() {
    const i = welt.selectedIndex;
    titel.textContent = welten[i][0];
    nummer.textContent = "WELT " + String(i + 1).padStart(2, "0") + " / " + welten.length + " ▾";
    ansicht=0;
    zeigeEtage(i);
    nummer.textContent+=" · 3 Etagen";
    const tour=[1,0,2].map(og=>stock(i,og).name).join(" · ");
    if(solo && !grad.selectedIndex){
      tipp.textContent=rolle.selectedIndex
        ? "Du startest schon getarnt. Stell dich neben ähnliche Dinge und bleib stehen."
        : "Nach 8 Sekunden geht’s los. Folge der türkisen Spur und tippe auf Fangen, sobald die Taste leuchtet.";
      tipp.textContent+=" "+tour+".";
      return;
    }
    const sek = [140, 110, 85][grad.selectedIndex] + radius.selectedIndex * 12;
    tipp.textContent =
      (solo ? vorlauf(11+3*radius.selectedIndex) : 15)+" s verstecken · " +
      sek +
      " s suchen. "+tour+". Eine Truhe pro Etage bringt je 3 Sterne. " +
      (grad.selectedIndex === 2 ? "Fehlgriff bremst, Wärmebild nur kurz. " : "") +
      (wahl.selectedIndex ? "" : "Party · Enten, Torten & Bananen! " + ereignisse[welt.selectedIndex]);
  }
  for (const f of [grad, radius, wahl, welt,rolle]) f.onchange = vorschau;
  vorschau();
  const los=knopf("Los geht’s",
      () => {
        if (solo) {
          s = neu();
          s.spieler.push(figur(id));
          bots.clear();
          for (let i = 1; i <= [2, 4, 7, 11][zahl.selectedIndex]; i++) {
            const p = person(
              "bot" + i,
              ["", "Pip", "Nova", "Kiki", "Milo", "Balu", "Maja", "Lulu", "Toto", "Flitz", "Rudi", "Pico"][i],
              i % 6,
              i % 3,
            );
            bots.set(p.id, {});
            s.spieler.push(p);
          }
          if (rolle.selectedIndex) s.spieler.push(s.spieler.shift());
          betreten("solo");
        }
        if (s.spieler.filter((p) => p.dabei).length < 2) {
          fenster(
            "Noch allein",
            text("Warte auf einen Mitspieler."),
            knopf("Zurück", () => dialog.close()),
          );
          return;
        }
        s.chaos = look.party = wahl.selectedIndex === 0;
        s.level = look.grad = grad.selectedIndex;
        look.welt = welt.selectedIndex;
        look.groesse = radius.selectedIndex;
        s.radius = 11 + 3 * look.groesse;
        speichern(key, look);
        runde(welt.selectedIndex, [1, 3, 5][art.selectedIndex], false);
      },
      true,
  );
  if(gruppenstart){
    const {feld,kopie,senden}=einladung();
    feld.hidden=true;
    const infozeile=text("");
    infozeile.setAttribute("aria-live","polite");
    const namen=text("");
    namen.className="gruppennamen";
    const einladen=senden?reihe(senden,kopie):kopie;
    const spiele=window.KoopRaum.spiele;
    const spiel=document.createElement("select");
    spiel.setAttribute("aria-label","Gruppenspiel");
    for(const e of spiele)spiel.add(new Option(e.name,e.key));
    spiel.value=s.gruppenspiel||"versteck";
    const einstellungen=reihe(grad,radius);
    const paare=text("");
    spiel.onchange=()=>{
      schnell=false;
      s.gruppenspiel=spiel.value;
      gruppenstatus();
    };
    const verstecken=los.onclick;
    los.onclick=()=>{
      const da=s.spieler.filter(p=>p.dabei);
      if(da.length<2)return;
      schnell=false;
      stadtStart=null;
      if(spiel.value==="versteck")verstecken();
      else spielStarten(spiel.value,da);
    };
    regeln.append(tipp);
    gruppenstatus=()=>{
      const da=s.spieler.filter(p=>p.dabei);
      const sichtbar=code.startsWith("offen-")&&!s.geschlossen;
      const ort=gelistet===true?"Auf /spiele sichtbar":gelistet===false?"Anzeige wird erneut versucht":"Wird auf /spiele angezeigt …";
      infozeile.textContent=offen?da.length+" / 12 · "+(sichtbar?ort:s.geschlossen?"Geschlossen":"Privat · Beitritt per Link"):"Gruppe wird geöffnet …";
      namen.textContent = da.map(p => {
        const name = p.id === id ? (sichtbar ? "Du (" + p.name + ")" : "Du") : p.name;
        return name + (p.mikro ? (p.stumm ? " 🎧" : " 🎙") : "");
      }).join(" · ");
      kopie.disabled=!offen;
      if(senden)senden.disabled=!offen;
      const paarspiel=spiel.value!=="versteck";
      panorama.hidden=einstellungen.hidden=regeln.hidden=paarspiel;
      paare.hidden=!paarspiel;
      paare.textContent=window.KoopRaum.vierer(spiel.value)?"Bis zu vier pro Runde. Größere Gruppen spielen parallel.":da.length<3?"Ihr spielt zu zweit. Die Gruppe bleibt beim Wechsel offen.":
        window.MixCatalog.some(m=>m.s===spiel.value)?"Zwei Teams · Ihr teilt euch die Steuerung eurer Seite.":"Alle spielen in einer Gruppenrunde.";
      los.disabled=!offen||da.length<2;
      los.textContent=los.disabled?"Warte auf Mitspieler …":"Runde starten";
      if(stadtStart){
        infozeile.textContent=da.length+" von "+stadtStart.anzahl+" da · Start, sobald alle da sind";
        los.textContent=los.disabled?"Warte auf Zusagen …":"Mit "+da.length+" starten";
        if(!los.disabled && da.length>=stadtStart.anzahl)los.onclick();
      }else if(schnell && !los.disabled)los.onclick();
    };
    gruppenwahl=()=>{
      gruppenstatus();
      if(stadtStart)fenster(window.KoopRaum.titel(startspiel),infozeile,namen,
        ...(stadtStart.fehlt.length?[text("Einladung fehlgeschlagen für "+stadtStart.fehlt.join(", "))]:[]),
        los,knopf("Gruppe verwalten",()=>{stadtStart=null;gruppenwahl()}),
        knopf("Verlassen",()=>location.replace("/spiele")));
      else if(schnell)fenster(window.KoopRaum.titel(startspiel),infozeile,namen,
        text("Öffentliche Gruppe · Die Runde startet automatisch, sobald ihr zu zweit seid."),
        los,knopf("Suche stoppen",()=>{schnell=false;abmelden?.();location.replace("/spiele")}));
      else if(s.fest)fest.tafel();
      else fenster(s.gruppenname||"Deine Gruppe",infozeile,...(s.geschlossen?[]:[einladen,feld]),namen,spiel,panorama,einstellungen,regeln,paare,los,
        reihe(knopf("Party starten",()=>fest.neu(5)),knopf("Stadt erkunden",()=>dialog.close())),knopf("Gruppe verwalten",verwaltung));
      dialog.scrollTop=0;
    };
    gruppenwahl();
  }else{
    fenster("Neue Runde",panorama,reihe(grad,radius),
      ...(solo?[reihe(rolle,zahl)]:[]),regeln,tipp,los);
  }
}
function runde(n, max, weiter) {
  gruppenwahl=gruppenstatus=null;
  dialog.close();
  ruhe();
  start(s, n, max, weiter, modus==="solo",1+Math.floor(Math.random()*1e9));
  if(modus==="solo" && s.level===0 && s.sucher===id)s.zeit=s.vorlauf=8;
  ort(n);
  ziele=modus==="solo" ? [feld,feld.oben,feld.keller].filter(Boolean).map(f=>plaetze({
    frei:f.route.frei,teile:f.teile.map(o=>o.typ<=-20?{...o,typ:kostuem(o)}:o)
  })) : null;
  aktionZeit=0;
  fase = "";
  hilfe=null;
  musik.currentTime = 0;
  musizieren();
  stand = 0;
  for (const k of bots.keys()) bots.set(k, {});
}
function ende() {
  const weiter = s.nr < s.max;
  const rang = [...s.spieler].sort((a, b) => b.punkte - a.punkte);
  const rek = look.rekord || 0;
  if (ichJetzt()?.punkte > rek) {
    look.rekord = ichJetzt().punkte;
    speichern(key, look);
  }
  const p = ichJetzt();
  const gewonnen = s.sieg === (s.sucher === id ? "Sucher gewinnt" : "Versteckte gewinnen");
  klang(gewonnen ? "sieg" : "ende");
  const statistik = reihe(...[
    [p?.gold ?? 0,"Gold"], [p?.serien ?? 0,"Serien"],
    s.sucher === id ? [p?.faenge ?? 0,"Gefangen"] : [p?.tricks ?? 0,"Getäuscht"],
  ].map(([zahl,name])=>{
    const el = text(name);
    const wert = document.createElement("b");
    wert.textContent = zahl;
    el.prepend(wert);
    return el;
  }));
  statistik.classList.add("bilanz");
  fenster(
    weiter ? "Zwischenstand" : s.sieg,
    ...(s.max > 1 ? [text("Turnier · Runde " + s.nr + " von " + s.max)] : []),
    statistik,
    rueckblick(s,bild.masken),
    text("Mein Bestwert · " + (look.rekord || 0) + " P."),
    ...rang.map((p, i) =>
      text((["🥇", "🥈", "🥉"][i] || i + 1 + ".") + " " + p.name + " · " + p.punkte + " P."),
    ),
    ...(host
      ? [
          knopf(
            weiter ? "Nächste Runde" : "Revanche",
            () => runde((s.welt + 1) % welten.length, s.max, weiter),
            true,
          ),
        ]
      : [text("Warte auf den Gastgeber …")]),
    ...(host && modus !== "solo" ? [knopf("Zum Stadtplatz", () => platz())] : []),
    knopf("Spielauswahl", heim),
  );
}
let spricht=false;
const stimmId=p=>p.id==="host"?s.stimme:p.id;
function sprachleiste() {
  // Im offenen Dialog liegt die Leiste im Menü. Beim Spielen bleibt sie
  // neben dem Spielrahmen, auch wenn dessen Elternseite den Body ausblendet.
  const box = document.createElement("div");
  box.id = "gruppenstimme";
  const hinweis = text("");
  hinweis.setAttribute("role", "status");
  const ende = knopf("Auflegen", () => netzwerk.stop());
  const tonAn = knopf("Ton starten", () => netzwerk.hoeren());
  const taste = knopf("", async () => {
    taste.disabled = true;
    fehler = "";
    try {
      await netzwerk.mikro();
    } catch {
      fehler = "Kein Zugriff. Mikrofon im Browser erlauben.";
    } finally {
      taste.disabled = false;
      malen();
    }
  });
  taste.innerHTML = '<svg width="21" height="21" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 10a7 7 0 0 0 14 0M12 17v5M8 22h8"/><path class="strich" d="M3 3l18 18"/></svg><span></span>';
  const pegel=knopf("Stimmen",()=>stimmen.showModal());
  const stimmen=document.createElement("dialog");
  stimmen.id="stimmmenue";
  const titel=document.createElement("h2");
  titel.textContent="Sprachchat";
  const liste=document.createElement("div");
  stimmen.append(titel,liste,knopf("Fertig",()=>stimmen.close(),true));
  box.append(taste, ende, tonAn, hinweis,pegel,stimmen);
  let stand="";
  const original=new WeakMap();
  const timer=setInterval(()=>{
    const mix=netzwerk?.mix;
    if(!mix)return;
    const leute=s.spieler.filter(p=>p.dabei);
    const aktiv=leute.filter(p=>p.mikro&&!p.stumm&&mix.redet(stimmId(p)));
    spricht=aktiv.length>0;
    const doc=document.querySelector("html>iframe:not([inert])")?.contentDocument;
    for(const ton of doc?.querySelectorAll("audio,video")||[]){
      if(spricht&&!original.has(ton)){
        original.set(ton,ton.volume);
        ton.volume*=.32;
      }else if(!spricht&&original.has(ton)){
        ton.volume=original.get(ton);
        original.delete(ton);
      }
    }
    pegel.classList.toggle("spricht",spricht);
    const wort=aktiv[0]?.name||"Stimmen";
    if(pegel.textContent!==wort)pegel.textContent=wort;
    if(!stimmen.open)return;
    const neu=JSON.stringify(leute.map(p=>[p.id,p.name,p.mikro,p.stumm]));
    if(stand!==neu){
      stand=neu;
      liste.replaceChildren(...leute.map(p=>{
        const zeile=document.createElement("label");
        zeile.append(text((p.id===id?"Du":p.name)+(p.stumm?" · stumm":p.mikro?"":" · ohne Mikro")));
        if(p.id!==id){
          const k=stimmId(p),regler=document.createElement("input");
          regler.type="range";regler.max=100;regler.value=mix.wert(k)*100;
          regler.oninput=()=>{mix.laut(k,+regler.value/100);mute.textContent=+regler.value?"Stumm":"Ton an"};
          const mute=knopf("Stumm",()=>{regler.value=+regler.value?0:100;regler.oninput()});
          zeile.append(regler,mute);
          regler.oninput();
        }
        return zeile;
      }));
    }
    [...liste.children].forEach((el,i)=>el.classList.toggle("spricht",aktiv.includes(leute[i])));
  },140);
  let fehler = "", verbunden = 0;
  function malen() {
    box.classList.toggle("live", mikro && !stumm);
    const label = !mikro ? "Sprachchat starten" : stumm ? "Mikro an" : "Stummschalten";
    taste.title = label;
    taste.setAttribute("aria-label", label);
    taste.lastChild.textContent = dialog.open ? label : !mikro ? "Mikro" : stumm ? "Stumm" : "An";
    pegel.hidden=ende.hidden = !mikro;
    ende.textContent = dialog.open ? "Auflegen" : "×";
    ende.setAttribute("aria-label", "Sprachchat beenden");
    hinweis.textContent = fehler || (mikro
      ? (verbunden ? (verbunden + 1) + " im Sprachchat" : "Noch niemand verbunden") +
        (stumm ? " · Mikro aus" : " · Mikro an")
      : "Mikro aus. Wenn du es einschaltest, hört dich die ganze Gruppe.");
    hinweis.hidden = !dialog.open && !fehler;
  }
  function platzieren() {
    if (dialog.open) ui.append(box);
    else document.documentElement.append(box);
    malen();
  }
  const wechsel = new MutationObserver(platzieren);
  wechsel.observe(dialog, { attributes: true, attributeFilter: ["open"] });
  tonAn.hidden = true;
  platzieren();
  return (status) => {
    if (status.aus) {
      clearInterval(timer);
      wechsel.disconnect();
      box.remove();
      return;
    }
    verbunden = status.verbunden;
    tonAn.hidden = !status.blockiert;
    if (mikro !== status.aktiv || stumm !== status.stumm) {
      mikro = status.aktiv;
      stumm = status.stumm;
      if (host) {
        Object.assign(ichJetzt(), { mikro, stumm });
        gruppenstatus?.();
      } else melden();
      musizieren();
    }
    malen();
  };
}
function schreibenFenster() {
  const verlauf = document.createElement("div");
  verlauf.id = "verlauf";
  verlauf.append(...chat.map(text));
  const el = document.createElement("input");
  el.placeholder = "Nachricht im Raum";
  el.maxLength = 96;
  function los() {
    const t = el.value.trim();
    if (!t || Date.now() - letzterChat < 900) return;
    letzterChat = Date.now();
    if (host) schreiben(ichJetzt(), t);
    else sende({ chat: t });
    el.value = "";
  }
  el.onkeydown = (e) => {
    if (e.key === "Enter") los();
  };
  fenster(
    "Raumchat",
    verlauf,
    el,
    knopf("Senden", los, true),
  );
  verlauf.scrollTop = verlauf.scrollHeight;
}
function freunde() {
  fenster(
    "Meine Gruppe",
    ...s.spieler
      .filter((p) => p.dabei)
      .map((p) =>
        knopf((look.freunde.includes(p.name) ? "★ " : "☆ ") + p.name + (p.mikro ? (p.stumm ? " · hört zu" : " · Mikro an") : ""), () => {
          look.freunde = look.freunde.includes(p.name)
            ? look.freunde.filter((n) => n !== p.name)
            : [...look.freunde, p.name];
          speichern(key, look);
          freunde();
        }),
      ),
    ...(host&&netzwerk?s.spieler.filter(p=>p.dabei&&p.id!==id).map(p=>knopf(p.name+" entfernen",()=>{
      if(confirm(p.name+" aus der Gruppe entfernen?")){netzwerk.entfernen(p.id);dialog.close()}
    })):[]),
    ...s.spieler.filter(p=>p.dabei&&p.id!==id).map(p=>reihe(
      knopf(p.name+(blockiert.has(p.id)?" zulassen":" blockieren"),()=>{
        if(blockiert.has(p.id))blockiert.delete(p.id);else blockiert.add(p.id);
        freunde();
      }),...(!host&&p.id!=="host"?[knopf("Melden",e=>{
        sende({meldung:p.id});e.currentTarget.disabled=true;e.currentTarget.textContent="An Leitung gesendet";
      })]:[]))),
    text("Auf diesem Gerät gemerkte Namen · " + (look.freunde.join(", ") || "Keine")),
    ...(host && s.phase === "platz"
      ? s.spieler
          .filter((p) => p.dabei)
          .map((p) => knopf("Zu " + p.name + " nach Hause", () => platz({ name: p.name, stil: p.haus || 0 })))
      : []),
  );
}
function verwaltung(){
  const feld=document.createElement("input");
  feld.setAttribute("aria-label","Gruppenname");
  feld.maxLength=22;
  feld.placeholder="Gruppenname";
  feld.value=s.gruppenname||"";
  const bild=liste(["🏝️ Insel","🚀 Rakete","🦊 Fuchs","🏆 Pokal","🌙 Mond","🌊 Welle"],s.logo||0,"Gruppenbild");
  const teile=[feld,bild,knopf("Speichern",()=>{
    s.gruppenname=feld.value.replace(/[<>&\p{Cc}\p{Cf}]/gu,"").trim().slice(0,22);
    s.logo=bild.selectedIndex;
    if(window.ArcadeGruppen?.liste().some(g=>g.code===code))window.ArcadeGruppen.merken(code,true,s.gruppenname,s.logo);
    auswahl();
  },true),...merker(),knopf("Mitglieder und Freunde",freunde)];
  teile.push(knopf("Zuschauen · "+(s.tribuene?"An":"Aus"),()=>{
    s.tribuene=!s.tribuene;verwaltung();
  }),text("Wartende sehen das Spielfeld bei Pong, Vier gewinnt, Stapel, Elfmeter, Schlange und Autorennen."));
  if(!s.geschlossen)teile.push(knopf("Gruppe schliessen",async()=>{
    s.geschlossen=true;
    netzwerk.sperren();
    const ab=abmelden;abmelden=null;
    gruppenstatus?.();
    auswahl();
    await ab?.();
  }),text("Nur die jetzige Gruppe bleibt. Auch Links funktionieren dann nicht mehr."));
  else teile.push(text("Diese Gruppe ist für neue Gäste geschlossen."));
  teile.push(knopf("Zurück",()=>auswahl()));
  fenster("Gruppe verwalten",...teile);
}
// Bei geordnetem Abschied übernimmt der älteste Gast einen neuen Raum.
// Nur dieser Gast erhält den Schlüssel zur öffentlichen Anzeige.
async function uebergabe(){
  const da=s.spieler.filter(p=>p.dabei&&p.id!==id);
  if(!da.length)return;
  const key=zufall(),offen=!!abmelden&&!s.geschlossen;
  const ziel=offen?await adresse(key):key;
  da.forEach((p,i)=>netzwerk.an(p.id,{folge:ziel,leitung:i===0?key:null}));
  await new Promise(r=>setTimeout(r,350));
}
async function folgen(m){
  if(!/^(offen-)?[a-f0-9]{32}$/.test(m.folge)||!ichJetzt()?.dabei)return;
  const frei=m.folge.startsWith("offen-");
  if(frei!==code.startsWith("offen-")&&!s.geschlossen)return;
  if(m.leitung){
    if(!/^[a-f0-9]{32}$/.test(m.leitung)||(frei?await adresse(m.leitung):m.leitung)!==m.folge)return;
    sessionStorage.setItem("cityFolge",JSON.stringify({key:m.leitung,frei,name:s.gruppenname,logo:s.logo}));
    location.replace("/versteck?uebernahme=1");
  }else{
    if(frei)sessionStorage.setItem("versteckBeitritt",m.folge.slice(6));
    setTimeout(()=>location.replace("/versteck?wechsel=1#"+m.folge),1400);
  }
}
async function heim() {
  if(host&&netzwerk)await uebergabe().catch(()=>{});
  if(abmelden)await Promise.race([abmelden(),new Promise(r=>setTimeout(r,1500))]);
  if (duo) parent.postMessage("mini-back", location.origin);
  else if (modus === "solo") location.replace("/versteck");
  else location.assign("/spiele");
}
function klangwahl(){
  return reihe(
      knopf(ton ? "Effekte an" : "Effekte aus", (e) => {
        look.ton = ton = !ton;
        speichern(key, look);
        studio.laut(ton && !document.hidden ? (spricht ? 0.23 : mikro || duo ? 0.60 : 1) : 0, sicht===3 ? blick : 0);
        e.currentTarget.textContent = ton ? "Effekte an" : "Effekte aus";
        if (ton) klang("gold");
      }),
      knopf(look.musik ? "Musik an" : "Musik aus", (e) => {
        look.musik = !look.musik;
        speichern(key, look);
        musizieren();
        e.currentTarget.textContent = look.musik ? "Musik an" : "Musik aus";
      }),
    );
}
function menü() {
  if(modus==="gruppe"&&s.phase==="platz"&&!s.mix){
    return fenster("Auf dem Stadtplatz",
      text("Ziehe den Kreis unten links zum Laufen. Über den Stadtplan erreichst du die Spiele und den Strand."),
      reihe(knopf("Chat",schreibenFenster),knopf("Mitglieder",freunde)),
      reihe(knopf("Mein Look",anziehen),knopf("Tanzen",()=>{dialog.close();eingabe("tanz")})),
      ...(!s.geschlossen?[knopf("Einladen",teilen)]:[]),
      klangwahl(),
      knopf("Zur Spieleseite",heim),knopf("Weiter",()=>dialog.close(),true));
  }
  fenster(
    "Versteck dich",
    ...(modus==="titel"?[
      knopf("Öffentliche Gruppe erstellen",oeffentlich,true),
      knopf("Private Gruppe erstellen",()=>gruppe()),
      knopf("Zu zweit über Arcade",()=>location.assign("/spiele?einladen=versteck"))
    ]:[]),
    ...(modus==="gruppe" && host && s.phase!=="platz"?[knopf("Spiel wechseln",()=>{platz();auswahl()},true)]:[]),
    ...(modus==="gruppe" && host && s.phase==="platz"?[knopf("Deine Gruppe",()=>auswahl(),true)]:[]),
    text(welten[s.welt][0] + " · " + welten[s.welt][6]),
    text(
      "Sammle 3 Münzen mit höchstens 5 Sekunden Abstand für 2 Extrapunkte. Auch ein Tanz nahe am Sucher bringt Punkte.",
    ),
    text(
      "Unten links ziehen zum Laufen, rechts wischen zum Umsehen. Ziehe zwei Finger im oberen Bildbereich auseinander oder zusammen, um die Entfernung zu ändern. Tippe auf die Minikarte, um die Kamera auszurichten. Am Computer läufst du mit WASD. Der Sucher muss dicht an ein Versteck heran und „Fangen“ drücken. Lauf die gelben Treppen hoch. Im OG sind die Abgänge türkis markiert. Die runden Schächte im EG verbinden beide Seiten.",
    ),
    ...(s.chaos || modus === "titel" ? [text("Party: Pfeifen legt eine Bananenschale. Verfehlst du beim Fangen dein Ziel, fliegt alle 4 Sekunden eine Torte in Blickrichtung. Sie macht aus einem Versteck kurz eine Ente!")] : []),
    text("Lauf auf eine Kiste oder einen Koffer zu und tippe kurz davor auf Springen (F). Türen öffnen von allein. Die goldene Tür ist der Lift. Im EG kannst du auch ins Untergeschoss fahren. Unter Objekte kannst du deine Tarnung drehen (R). Wer dem Sucher mit einem Sprung entwischt, sammelt 2 Sterne."),
    text("Mit „Spuren“ siehst du 5 Sekunden lang frische Fußabdrücke, auch die von Kopien. Als Versteckter kannst du einmal mit deiner laufenden Kopie tauschen. Beides geht auch mit E."),
    ...(modus === "gruppe" || modus === "duo"
      ? [reihe(knopf("Chat", schreibenFenster), knopf("Gruppe", freunde))]
      : []),
    ...(modus === "gruppe" ? [knopf("Link teilen", teilen)] : []),
    ...(modus !== "solo" ? [knopf("Mein Look", anziehen)] : []),
    klangwahl(),
    ...(host && s.phase !== "platz" && modus !== "solo"
      ? [knopf("Runde beenden und zurück zum Platz", () => platz())]
      : []),
    ...(host && modus === "solo" ? [knopf("Andere Welt spielen", () => auswahl(true))] : []),
    knopf("Zur Spieleseite", () => modus==="solo" ? location.assign("/spiele") : heim()),
    knopf("Weiter", () => dialog.close(), true),
  );
}
const ansichten = ["Normal", "Weit", "Nah", "3D"];
const gespeichert = lesen("insel3d.sicht");
let sicht = [0,1,2,3].includes(gespeichert) ? gespeichert : 0;
let blick=0, neigung=.68, drehen, rundenKey, zielBlick=0, zielNeigung=.68;
let zweiter,ursprung,abstand3D=1,zielAbstand=1;
function zoomen(faktor){
  if(sicht!==3){sicht=3;blick=zielBlick=0;kameraText();}
  zielAbstand=Math.max(.74,Math.min(1.46,zielAbstand*faktor));
}
function ausrichten(){
  zielAbstand=1;
  const p=ichJetzt();
  // Vom Rand entlang des freien Quergangs ins Spielfeld schauen.
  zielBlick=!p || s.phase==="platz" ? 0 : Math.abs(p.x)>=3
    ? Math.sign(p.x)*Math.PI/2 : p.z<0 ? Math.PI : 0;
  zielNeigung=.68;
  blick=zielBlick;
  neigung=zielNeigung;
}
function kameraBewegen(dt){
  if(sicht!==3)return;
  if(kameraFinger && finger!=null && s.phase==="verstecken"){
    zielBlick-=joystick[0]*Math.min(.06,dt)*2.45;
    zielNeigung=Math.max(.38,Math.min(1.12,zielNeigung-joystick[1]*Math.min(.06,dt)));
  }
  const k=1-Math.exp(-Math.max(0,dt)*32);
  abstand3D+=(zielAbstand-abstand3D)*k;
  blick+=(zielBlick-blick)*k;
  neigung+=(zielNeigung-neigung)*k;
}
function perspektive() {
  const key = s.welt + ":" + s.nr + ":" + (s.phase==="platz");
  if (key===rundenKey) return;
  rundenKey=key;
  ausrichten();
  const wahl = lesen(s.welt===hafen ? "insel3d.kai" : "insel3d.sicht");
  sicht = [0,1,2,3].includes(wahl) ? wahl : 3;
  kameraText();
}
function darfKopieren() {
  const p=ichJetzt();
  return p && p.dabei && !p.aus && !p.ente && !p.schreck && s.sucher!==id &&
    (s.phase==="verstecken" || s.phase==="jagd") && !mix.aktiv;
}
function verwandeln(form) {
  if (!darfKopieren() || !bild.masken.has(form)) return;
  const p=ichJetzt();
  if(p.form===form){eingabe("drehen");return info("Tarnung gedreht",750);}
  if (p.cd.wechsel>0) return info("Wechsel in " + Math.ceil(p.cd.wechsel) + " s",750);
  eingabe("wechsel",form);
}
function objekte() {
  if (!darfKopieren() || !bild.masken?.size) return;
  bild.vorschau();
  const liste=document.createElement("div");
  liste.id="objekte";
  const reihenfolge = ([id,m]) => id<20 ? 0 : m.name==="Haus" ? 2 : 1;
  for (const [form,eintrag] of [...bild.masken].sort((a,b)=>reihenfolge(a)-reihenfolge(b))) {
    const b=knopf(eintrag.name,()=>{
      dialog.close();
      verwandeln(form);
    });
    b.dataset.form=form;
    b.disabled=ichJetzt().form===form;
    b.prepend(eintrag.bild);
    liste.append(b);
  }
  fenster("Objekt wählen",knopf("Tarnung um 90° drehen",()=>{
    eingabe("drehen");
    dialog.close();
  }),text("Oder tippe im Spiel direkt auf einen Gegenstand."),liste);
}
addEventListener("pointerdown", e=>{
  if (dialog.open || modus==="titel" || mix.aktiv ||
      e.target.closest("button,footer,header,dialog,#kompass") || e.button!==0) return;
  if(e.pointerType==="touch" && finger==null && e.clientX<innerWidth*.43 &&
      e.clientY>innerHeight*.49 && pad.style.visibility!=="hidden"){
    const b=pad.getBoundingClientRect();
    ursprung={x:e.clientX,y:e.clientY,gezogen:false};
    pad.style.transform="translate("+(e.clientX-b.left-b.width/2)+"px,"+(e.clientY-b.top-b.height/2)+"px)";
    startLenken(e);
    return;
  }
  if(zweiter)return;
  e.target.setPointerCapture(e.pointerId);
  if(drehen){
    drehen.gezogen=true;
    zweiter={id:e.pointerId,x:e.clientX,y:e.clientY};
    return;
  }
  drehen={id:e.pointerId,x:e.clientX,y:e.clientY,startX:e.clientX,startY:e.clientY,gezogen:false};
});
addEventListener("pointermove", e=>{
  if(zweiter && drehen){
    const punkt=e.pointerId===zweiter.id?zweiter:e.pointerId===drehen.id?drehen:null;
    if(!punkt)return;
    const distanz=()=>Math.max(28,Math.hypot(zweiter.x-drehen.x,zweiter.y-drehen.y));
    const alt=distanz();
    punkt.x=e.clientX;punkt.y=e.clientY;
    zoomen(alt/distanz());
    return;
  }
  if (drehen?.id!==e.pointerId) return;
  if(!drehen.gezogen && Math.hypot(e.clientX-drehen.startX,e.clientY-drehen.startY)>7){
    drehen.gezogen=true;
    if(sicht!==3){
      sicht=3;
      blick=zielBlick=0;
      kameraText();
    }
  }
  if (!drehen.gezogen || sicht!==3) return;
  const faktor=Math.PI/Math.max(370,Math.min(610,innerWidth));
  zielBlick-=(e.clientX-drehen.x)*faktor;
  zielNeigung=Math.max(.38,Math.min(1.12,zielNeigung-(e.clientY-drehen.y)*faktor*.48));
  drehen.x=e.clientX;
  drehen.y=e.clientY;

});
$("welt").addEventListener("wheel",e=>{
  if(dialog.open||modus==="titel"||mix.aktiv||e.ctrlKey)return;
  e.preventDefault();
  zoomen(Math.exp(e.deltaY*.0012));
},{passive:false});
function loslassen(e) {
  if(zweiter?.id===e.pointerId){zweiter=null;return;}
  if(drehen?.id===e.pointerId && zweiter){drehen={...zweiter,gezogen:true};zweiter=null;return;}
  if (drehen?.id!==e.pointerId) return;
  const tipp=!drehen.gezogen && Math.hypot(e.clientX-drehen.startX,e.clientY-drehen.startY)<=8;
  drehen=null;
  if (e.type!=="pointerup" || !tipp || dialog.open || !darfKopieren()) return;
  objektTipp(e);
}
function objektTipp(e){
  const form=bild.treffer(e.clientX,e.clientY);
  if (form!==undefined) verwandeln(form);
  else info("Tippe auf ein Objekt oder öffne „Objekte“",1100);
}
addEventListener("pointerup",loslassen);
addEventListener("pointercancel",loslassen);
addEventListener("lostpointercapture",loslassen);
function kameraText() {
  $("sicht").textContent = ansichten[sicht];
  $("sicht").setAttribute("aria-label", "Kamera " + ansichten[sicht] + ". Wechseln zu " + ansichten[(sicht+1)%ansichten.length]);
}
kameraText();
$("sicht").onclick = () => {
  sicht = (sicht + 1) % ansichten.length;
  speichern(s.welt===hafen ? "insel3d.kai" : "insel3d.sicht", sicht);
  if (sicht===3) info("Auf dem Spielfeld wischen zum Umsehen",2100);
  kameraText();
};
$("mehr").onclick = menü;
$("heim").onclick = heim;
$("solo").onclick = () => auswahl(true);
$("kleid").onclick = anziehen;
$("oeffentlich").onclick=oeffentlich;
$("gruppe").onclick = () => gruppe();
const pad = $("pad");
let finger,kameraFinger=false;
// Änderungen sofort übertragen, die regelmäßigen Pakete sichern den Zustand ab.
let letzteLenkung=-Infinity, steht=true;
function lenkungSenden(stopp=false){
  if(host || (!kanal && !netzwerk))return;
  const jetzt=performance.now();
  if(!steht && !stopp && jetzt-letzteLenkung<32)return;
  if(steht && stopp && finger!=null)return;
  steht=stopp;
  letzteLenkung=jetzt;
  sende({v:richtung()});
}
function lenken(e) {
  if (e.pointerId !== finger) return;
  const b = pad.getBoundingClientRect(),
    x = e.clientX - (ursprung?.x ?? b.left+b.width/2),
    z = e.clientY - (ursprung?.y ?? b.top+b.height/2),
    l = Math.hypot(x,z),
    tempo = Math.min(1, Math.max(0,(l/b.width-.035)/.23));
  if(ursprung&&!ursprung.gezogen){
    if(l<7)return;
    ursprung.gezogen=true;
  }
  joystick = l ? [tempo*x/l,tempo*z/l] : [0,0];
  lenkungSenden(!tempo);
  pad.firstChild.style.transform =
    "translate(" + joystick[0] * b.width * 0.27 + "px," + joystick[1] * b.width * 0.27 + "px)";
}
pad.onpointerdown=startLenken;
function startLenken(e){
  if (finger!=null || e.button!==0) return;
  kameraFinger=s.sucher===id && s.phase==="verstecken";
  if(kameraFinger && sicht!==3){sicht=3;blick=zielBlick=0;kameraText();}
  finger = e.pointerId;
  pad.setPointerCapture(finger);
  lenken(e);
};
addEventListener("pointermove",lenken);
for(const art of ["pointerup","pointercancel","lostpointercapture"])addEventListener(art,endeLenken);
function endeLenken(e){
  if(e.type==="lostpointercapture" && e.target!==pad)return;
  if (e.pointerId === finger) {
    const tipp=ursprung && !ursprung.gezogen && e.type==="pointerup";
    ursprung=null;
    pad.style.transform="";
    finger = null;
    kameraFinger=false;
    joystick = [0,0];
    pad.firstChild.style.transform = "";
    steuer.set(id,richtung());
    lenkungSenden(true);
    if(tipp && darfKopieren())objektTipp(e);
  }
};
addEventListener("keydown", (e) => {
  if (dialog.open || modus === "titel") return;
  tasten.add(e.code);
  if(e.code==="KeyF" && !e.repeat)eingabe("sprung");
  if(e.code==="KeyR" && !e.repeat && darfKopieren())eingabe("drehen");
  if (e.code === "KeyQ" && !e.repeat) eingabe("quak");
  if (e.code === "KeyE" && !e.repeat) {
    eingabe(s.sucher === id ? "spur" : kopieDa() ? "tausch" : "kopie");
  }
  if (e.code === "Space" && !e.repeat) {
    e.preventDefault();
    s.sucher === id ? eingabe("fang") : objekte();
  }
});
addEventListener("keyup", (e) => tasten.delete(e.code));
addEventListener("blur", ruhe);
function richtung() {
  if(kameraFinger && s.phase==="verstecken")return [0,0];
  const hat = (a, b) => Number(tasten.has(a) || tasten.has(b));
  const [x,z] = [
    hat("ArrowRight", "KeyD") - hat("ArrowLeft", "KeyA") || joystick[0],
    hat("ArrowDown", "KeyS") - hat("ArrowUp", "KeyW") || joystick[1],
  ];
  const w = sicht===3 ? blick : 0;
  const l = Math.max(1, Math.hypot(x,z));
  const dx=(x*Math.cos(w)+z*Math.sin(w))/l, dz=(z*Math.cos(w)-x*Math.sin(w))/l;
  // Kleine Daumenabweichungen entlang der Gänge ausgleichen.
  if(finger!=null){
    if(Math.abs(dx)<.2*Math.abs(dz)) return [0,Math.sign(dz)*Math.min(1,Math.hypot(dx,dz))];
    if(Math.abs(dz)<.2*Math.abs(dx)) return [Math.sign(dx)*Math.min(1,Math.hypot(dx,dz)),0];
  }
  return [dx,dz];
}
function botzug(dt) {
  const j = spieler(s.sucher);
  if (!j || s.phase === "ende") return;
  for (const [k, b] of bots) {
    const p = spieler(k);
    if (!p || p.aus) continue;
    steuer.set(k,etagenzug(s,feld,p,j,b,bots,ziele,dt));
  }
}
const quak=$("quak");
quak.onclick = () => { quak.disabled = true; eingabe("quak"); };
function entenJagd(p, wartet) {
  quak.hidden = !(s.chaos && wartet && !p.aus && p.enten < 3);
  if (quak.hidden) return;
  const [x,y]=[[24,57],[76,44],[50,72]][p.enten];
  quak.style.left=x+"%";
  quak.style.top=y+"%";
  quak.disabled = p.cd.quak > 0;
  const t="Ente " + (p.enten+1) + "/3";
  if (quak.lastElementChild.textContent !== t) quak.lastElementChild.textContent=t;
}
const kopieDa = () => s.kopien?.find(q => q.von === id && q.og===ichJetzt()?.og && !q.getauscht && q.t > 0);
let letzteWelle = 0;
let fase = "",
  klangId = 0,
  vorher = performance.now(),
  pause = 0;
const kompass = $("kompass"), pinsel = kompass.getContext("2d");
let plan, breite;
kompass.onclick=()=>{
  if(dialog.open||mix.aktiv)return;
  sicht=3;
  ausrichten();
  kameraText();
};
function lageplan(p) {
  kompass.hidden = !p || p.aus || !["verstecken","jagd"].includes(s.phase);
  if (kompass.hidden) return;
  const r=s.radius || 11;
  const kartenschluessel=[s.welt,r,s.planNr,p.og].join("/");
  if (breite!==kartenschluessel) {
    breite=kartenschluessel;
    plan=document.createElement("canvas");
    plan.width=plan.height=(2*r+1)*8;
    const g=plan.getContext("2d");
    g.fillStyle="#214558";
    g.fillRect(0,0,plan.width,plan.height);
    for (let i=0;i<4;i++) {
      g.save();
      g.translate(8*r+4,8*r+4);
      g.rotate(-Math.PI*i/2);
      g.fillStyle=(s.welt===hafen ? bezirke[i][2] : farbweg(s.welt,i))+"88";
      g.fillRect(-9,-8*r,18,8*(r-2));
      g.restore();
    }
    const etagen=feld;
    for (const {x,z,typ} of (ebene(etagen,p)).teile) {
      g.fillStyle=typ===-1 ? "#6396a8" : [-4,-5,-17,-18].includes(typ) ? "#dbf6ef" : "#8ca9ae";
      g.fillRect((r+x)*8,(r+z)*8,8,8);
    }
    if(p.og!==2)for(const d of [-1,1]){
      g.fillStyle=p.og?"#51fff0":"#ffca41";
      g.fillRect(8*r+4+52*d-9,8*r+4+28*d-16,18,32);
      g.fillStyle="#15283a";
      for(let i=-1;i<=1;i++)g.fillRect(8*r+4+52*d-7,8*r+3+28*d+i*7,14,3);
    }
    const lift=(ebene(etagen,p)).lift;
    if(lift){
      const x=8*(r+lift.x)+4,z=8*(r+lift.z)+4;
      g.fillStyle="#ffce45";
      g.fillRect(x-8,z-8,16,16);
      g.fillStyle="#15283a";
      g.font="bold 15px system-ui";
      g.fillText(p.og===1?"↓":"↑",x-6,z+5);
    }
    if(!p.og)for(const {x,z} of garten) {
      g.fillStyle="#22ffea";
      g.beginPath();
      g.arc((r+x+.5)*8,(r+z+.5)*8,6,0,Math.PI*2);
      g.fill();
    }
  }
  // Im Solotraining zusätzlich den Weg zum nächsten Ziel zeigen.
  pinsel.save();
  pinsel.clearRect(0,0,200,200);
  pinsel.translate(100,100);
  pinsel.rotate(sicht===3 ? blick : 0);
  pinsel.drawImage(plan,-plan.width/2-p.x*8,-plan.height/2-p.z*8);
  if(hilfe?.weg.length){
    pinsel.beginPath();
    pinsel.moveTo(0,0);
    for(const q of hilfe.weg)pinsel.lineTo((q.x-p.x)*8,(q.z-p.z)*8);
    pinsel.strokeStyle="#58ffe0";pinsel.lineWidth=6;pinsel.stroke();
  }
  if (sicht===3) pinsel.rotate(-blick);
  else pinsel.rotate(Math.PI-p.w);
  pinsel.beginPath();
  pinsel.moveTo(0,-17);
  pinsel.lineTo(12,13);
  pinsel.lineTo(0,8);
  pinsel.lineTo(-12,13);
  pinsel.closePath();
  pinsel.strokeStyle="#102034";
  pinsel.lineWidth=6;
  pinsel.stroke();
  pinsel.fillStyle="#ffdd46";
  pinsel.fill();
  pinsel.restore();
  pinsel.fillStyle="#081f31";
  pinsel.fillRect(59,155,82,39);
  pinsel.fillStyle=p.og?"#51fff0":"#ffca41";
  pinsel.font="bold 30px system-ui";pinsel.textAlign="center";
  pinsel.fillText(etage[p.og],100,185);
}
let hilfe;
function hud() {
  const p = ichJetzt(),
    sucht = s.sucher === id,
    platzModus = s.phase === "platz";
  const ueben=modus==="solo" && s.level===0 && p && !p.aus;
  hilfe=ueben && sucht && s.phase==="jagd" ? lernweg(s,feld,p) : null;
  const lotse=$("lotse");
  const tarnhilfe=ueben && !sucht && s.phase==="verstecken";
  lotse.hidden=!hilfe && !tarnhilfe;
  if(tarnhilfe){
    const t=Math.hypot(p.vx,p.vz)>.12?"Stehen bleiben zum Tarnen":"Wechseln? Objekt antippen";
    if(lotse.textContent!==t)lotse.textContent=t;
  }
  if(hilfe){
    const t=hilfe.fangen?"Jetzt fangen!":hilfe.wechsel?(p.og?"Zur Treppe ins EG":"Zur Treppe ins OG"):hilfe.lift?(p.og===2?"Lift ↑ EG":"Lift ↓ UG"):"Folge der Spur";
    if(lotse.textContent!==t)lotse.textContent=t;
  }
  lageplan(p);
  if (modus === "titel") {
    $("status").textContent = "";
    return;
  }
  if (!p) {
    $("status").textContent = "Verbinde …";
    return;
  }
  if (dialog.open && $("objekte") && !darfKopieren()) dialog.close();
  entenJagd(p,sucht && s.phase==="verstecken");
  const da = s.spieler.filter((q) => q.dabei);
  if (fase !== s.phase + s.nr) {
    fase = s.phase + s.nr;
    if (s.phase === "verstecken" || s.phase === "platz") klangId = 0;
    if (s.phase === "verstecken" || s.phase === "jagd") klang(s.phase);
    letzteWelle = 0;
    musizieren();
    if (s.phase === "ende") ende();
    if (p.aus && s.phase === "jagd") info("Du schaust bis zur nächsten Runde zu.");
    if (s.phase === "verstecken")
      info(
        welten[s.welt][0] +
          " · " +
          (sucht ? s.chaos ? "Tippe 3 Enten für +1 Punkt!" : "Präge dir die Gegenstände ein." : s.chaos ? "Pfeifen legt eine Bananenfalle!" : "Finde ein Versteck und bleib stehen."),
        4200,
      );
    if(ueben && s.phase==="verstecken" && !sucht) info("Du bist schon getarnt. Such dir ein passendes Versteck.",4400);
    else if (s.phase === "verstecken" && !sucht) info("Links laufen · Rechts umsehen · Objekt zum Tarnen antippen",3900);
    else if (s.phase === "verstecken") info("Jetzt umsehen · Laufen nach dem Countdown",3500);
    if(ueben && sucht && s.phase==="jagd")info("Folge der türkisen Spur am Boden",2300);
    else if (s.phase === "jagd" && !p.aus)
      info(sucht ? s.chaos ? "Fangen wirft bei Fehlschuss eine Torte!" : "Folge den Spuren und tippe aus der Nähe auf Fangen!" : "Der Sucher ist unterwegs! Achte auf den Herzschlag.");
  }
  const jagd = s.phase === "jagd";
  const event = jagd && s.einsatz > 0;
  const distanz = jagd && !sucht && !p.aus && spieler(s.sucher) ? abstand(p,spieler(s.sucher)) : Infinity;
  const gefahr = Math.max(0,1-distanz/5);
  const aktiv = jagd || s.phase === "verstecken";
  studio.laut(ton && !document.hidden ? (spricht ? 0.23 : mikro || duo ? 0.60 : 1) : 0, sicht===3 ? blick : 0);
  if (aktiv && ton) studio.umgebung(s,p,gefahr,feld);
  $("reiz").className = !jagd || p.aus ? "" : p.scan ? "suche" : p.schutz ? "schutz" : p.boost ? "tempo" : gefahr ? "nah" : "";
  $("reiz").style.setProperty("--alarm",gefahr.toFixed(2));
  $("uhr").hidden = !aktiv;
  if (aktiv) {
    $("uhr").firstChild.style.transform = "scaleX(" + Math.max(0,s.zeit/(jagd?s.dauer:(s.vorlauf||15))) + ")";
    $("uhr").className = jagd && s.zeit<=10 ? "knapp" : "";
  }
  if (event && s.puls !== letzteWelle) {
    letzteWelle = s.puls;
    if(s.welt!==hafen || !s.pfiffIn) info(ereignisse[s.welt], 2800);
    if (s.welt!==hafen) klang("ereignis");
  }
  document.body.classList.toggle("nacht", event && [4, 11].includes(s.welt));
  document.body.classList.toggle("finale", jagd && s.zeit <= 20);
  if (look.musik && jagd && s.zeit <= 20 && musik.playbackRate === 1) musizieren();
  $("stand").hidden = !jagd;
  if (jagd) {
    const offen = da.filter((q) => !q.aus && q.id !== s.sucher).length;
    const extra = p.aus ? "" : s.pfiffIn>0 && s.pfiffIn<=4 ? "Pfiff in "+Math.ceil(s.pfiffIn)+" s" : p.spur ? "Spuren " + Math.ceil(p.spur) + " s"
      : p.scan ? "Wärmebild " + Math.ceil(p.scan) + " s"
      : gefahr ? "♥ Sucher nah" : p.fenster ? p.kette + "/3 · " + Math.ceil(p.fenster) + " s" : "";
    const ort=!extra&&!p.aus?" · "+raum(s.welt,p):"";
    const wert = (lauf(p.x,p.z)?"Treppe · ":etage[p.og]+" · ")+"★ " + p.punkte + "   ·   " + offen + " übrig" + (extra ? "   ·   " + extra : ort);
    if ($("stand").textContent !== wert) $("stand").textContent = wert;
  }
  for (const e of s.effekte)
    if (e.uid > klangId) {
      klangId = e.uid;
      if (e.id===id && (e.a==="gold" || e.a==="serie")) globalThis.Sternpass?.punkt();
      if (e.a==="signal" || e.id === id || ["treffer","reingelegt","pfiff","rutsch","sahne","platsch"].includes(e.a)
          || (jagd && e.a === "quak" && abstand(p,e)<7)) klang(e.a==="schatz"?"gold":e.a,e);
      if (e.a==="signal" && sucht) {
        const w=sicht===3 ? blick : 0;
        const x=(e.x-p.x)*Math.cos(w)-(e.z-p.z)*Math.sin(w);
        const z=(e.x-p.x)*Math.sin(w)+(e.z-p.z)*Math.cos(w);
        const d=Math.hypot(x,z);
        if(e.og!==p.og) info("Pfiff aus dem "+["Erdgeschoss","Obergeschoss","Keller"][e.og],1900);
        else info("Pfiff "+(Math.abs(x)>Math.abs(z) ? x<0?"links":"rechts" : z<0?"vor dir":"hinter dir")+
          (d<4?" · ganz nah":d<9?" · in der Nähe":" · weit weg"),1900);
      }else if(e.a==="signal" && e.id===id){
        info("Dein Pfiff war zu hören. Zeit zum Wechseln!",1800);
      }
      if (e.a === "sahne") {
        if (e.id === id) bonus("QUAAK! Du bist eine Ente!", "ente");
        else if (sucht) bonus("Sahne-Treffer!", "ente");
      }
      if (e.a === "rutsch") {
        if (sucht) bonus("Wuuups!", "rutsch");
        if (e.von === id) bonus("Ausgerutscht! +1 ★", "rutsch");
      }
      if (e.a === "wurf" && sucht) bonus("Flieg, Torte!", "wurf");
      if (e.id === id) {
        if (e.a === "wechsel") bonus(bild.masken.get(p.form)?.name || "Getarnt", "wechsel");
        if (e.a === "quak") bonus(sucht && p.enten === 3 ? "Entenkönig! +1 ★" : "QUAAK!", "ente");
        if (e.a === "pfiff" && s.chaos) info("Banane liegt! Jetzt schnell weg.",1350);
        if(e.a==="lift"||e.a==="keller")info(etage[e.og]+" · "+stock(s.welt,e.og).name,1650);
        if(e.a==="flucht")bonus("Entwischt! +2 ★","serie");
        if (e.a === "schatz") bonus("Schatz gefunden! +3 ★", "serie");
        if (e.a === "gold") bonus("+" + e.wert + " ★", e.a);
        if (e.a === "serie") bonus("Dreierserie  +" + e.wert + " ★", e.a);
        if (e.a === "tausch") bonus("Getauscht!", e.a);
        if (e.a === "gefangen") bonus("Erwischt!", e.a);
        if (e.a === "scan" && s.scanRadius) info("Wärmebild bis "+s.scanRadius+" Felder",1200);
        if (e.a === "spur") info("Frische Spuren sind rot. Auch Kopien laufen!", 1900);
      }
      if (e.a === "reingelegt") info("Reingelegt! Nur eine Attrappe.", 1300);
      if (e.a === "mut") info("Mutiger Tanz! Bonuspunkte", 1050);
      if (e.a === "kopie" && e.id === id) info("Tippe auf Tauschen, um zur Kopie zu springen!", 2000);
      if (e.a === "treffer" && sucht) {
        const spruch=["Erwischt!","Das Möbelstück hat Beine!","Endstation Sofakissen!","Du wackelst verdächtig!"];
        info((s.chaos ? spruch[p.faenge%4] : spruch[0]) + " +2 Punkte",1150);
      }
      if(e.a==="pfiff" && sucht && e.og!==p.og)info("Pfiff aus dem "+etage[e.og],1600);
      else if (e.a === "pfiff" && sucht)
        info(sicht===3 ? "Pfiff! Hör auf die Richtung." : "Pfiff " + (e.x < p.x ? "links" : "rechts") + " " + (e.z < p.z ? "oben" : "unten"), 1250);
    }
  const wartet = sucht && s.phase === "verstecken",
    tor = !p.og && garten.some((t) => abstand(t, p) < 1.25);
  const label = platzModus
    ? s.mix ? "Warte auf Partner · "+window.KoopRaum.titel(s.mix.key) : (s.haus ? "Bei " + s.haus.name : "Stadtplatz") + " · " + da.length
    : s.phase === "ende"
      ? s.sieg
      : (p.aus ? "Zuschauen" : wartet ? "Suche in" : p.rutsch ? "Rutsch!" : p.ente ? "Ente" : sucht ? "Suche" : p.schutz ? "Unsichtbar" : bild.masken.get(p.form)?.name || dinge[p.form] || "Getarnt") +
        (wartet ? " " : " · ") +
        Math.ceil(s.zeit) +
        " s";
  if ($("status").textContent !== label) $("status").textContent = label;
  const kopie = kopieDa();
  const einfach=ueben && !s.chaos;
  const lift=aktiv && amLift(ebene(feld,p),p);
  const sign = [einfach,lift,lift&&p.og,s.phase, p.aus, sucht, tor, host, da.length, !!s.haus,s.geschlossen, !!kopie].join();
  if (sign !== alt) {
    alt = sign;
    const liste = [];
    const add = (a, t, g = false) => {
      const b = knopf(t, a==="wechsel" ? objekte : () => eingabe(a), g);
      b.dataset.a = a;
      b.dataset.t = t;
      liste.push(b);
    };
    if (s.phase === "ende") liste.push(knopf("Ergebnis", ende, true));
    else if (platzModus) {
      if (duo && !kanal?.namen && da.length > 1) liste.push(knopf("Minispiele",()=>parent.KoopRaum.auswahl(true)));
      if (host) liste.push(knopf(modus==="gruppe"?"Deine Gruppe":"Runde starten", () => auswahl(), true));
      else if (!s.haus) liste.push(knopf("Gruppe", freunde));
      liste.push(knopf("Chat",schreibenFenster));
      if(modus!=="gruppe")add("tanz","Tanz");
      if (host && s.haus) liste.push(knopf("Stadtplatz", () => platz()));
    } else if (!p.aus && !wartet) {
      if (sucht) {
        add("fang", "Fangen", true);
        if(!einfach){
          add("scan", "Wärmebild");
          add("spur", "Spuren");
        }
        add("sprint", "Sprint");
      } else {
        add("wechsel", "Objekte", true);
        if(!einfach){
          if (kopie) add("tausch","Tauschen",true);
          else add("kopie", "Kopie");
          add("pfiff",s.chaos ? "🍌 Pfeifen" : "Pfeifen");
          add("tanz", "Tanz");
        }
        add("geist", einfach?"Unsichtbar":"Tarnen");
      }
      add("sprung","Springen");
      if(lift){
        add("lift",["Lift ↑ OG","Lift ↓ EG","Lift ↑ EG"][p.og],true);
        if(!p.og && feld.keller)add("keller","Lift ↓ UG");
      }
      if (tor) add("tunnel", "Schacht");
    }
    $("aktionen").replaceChildren(...liste);
    pad.style.visibility = p.aus || s.phase === "ende" ? "hidden" : "visible";
    pad.classList.toggle("umsehen",wartet);
    pad.setAttribute("aria-label",wartet?"Kamera drehen":"Laufen");
  }
  for (const b of $("aktionen").querySelectorAll("[data-a]")) {
    if(b.dataset.a==="sprung")b.classList.toggle("bereit",!p.cd.sprung && !!absprung(ebene(feld,p),p));
    if(b.dataset.a==="fang")b.classList.toggle("bereit",!!hilfe?.fangen && !p.cd.fang);
    const cd = Math.ceil((["keller","lift"].includes(b.dataset.a)?p.cd.keller||p.cd.lift:p.cd[b.dataset.a]) || 0);
    if(b.dataset.a==="keller"||b.dataset.a==="lift")
      b.classList.toggle("bereit",!!hilfe?.lift && !cd && b.dataset.a===(p.og?"lift":"keller"));
    b.disabled = cd > 0 || p.schreck > 0 || (!!p.ente && ["wechsel","tausch","geist"].includes(b.dataset.a));
    if (b.dataset.a === "fang" && s.chaos) b.dataset.t = p.cd.torte ? "Fangen" : "Fangen 🍰";
    const t = b.dataset.t + (cd ? " " + cd : b.dataset.a === "tausch" && kopie ? " " + Math.ceil(kopie.t) : "");
    if (b.textContent !== t) b.textContent = t;
  }
}
const namen = new Map(),schilder=[];
function nameZeigen(p, x, y, entfernung) {
  let el = namen.get(p.id);
  if (!el) {
    el = document.createElement("span");
    namen.set(p.id, el);
    $("namen").append(el);
  }
  if(!stadtweg.hidden&&!p.tanz){
    x=Math.max(49,Math.min(innerWidth-49,x));
    const hoch=(p.titel?2:1)+(p.name.length>10?1:0)+(p.titel?.length>10?1:0);
    const h=12+18*hoch;
    for(let i=0;i<schilder.length;i++){
      const o=schilder[i];
      if(Math.abs(o.x-x)<96&&y>o.oben&&y-h<o.unten){
        y=o.oben-3;i=-1;
      }
    }
    if(y-h<120||y>innerHeight-70)return;
    schilder.push({x,oben:y-h,unten:y});
  }
  el.classList.toggle("spricht",!!(p.mikro&&!p.stumm&&netzwerk?.mix.redet(stimmId(p))));
  el.hidden = false;
  el.style.left = x + "px";
  el.style.top = y + "px";
  const t = !stadtweg.hidden&&p.id===id&&!p.tanz ? "Du" : entfernung ? "🔥 " + entfernung : p.tanz ? "♫" : s.phase === "platz" ? (p.stern?"★ ":"")+p.name+(p.titel?"\n"+p.titel:"") : "🔥";
  if (el.textContent !== t) el.textContent = t;
}
function läuft() {
  return !(
    host &&
    modus !== "solo" &&
    s.phase !== "platz" &&
    s.phase !== "ende" &&
    s.spieler.some((p) => !p.dabei && !p.aus)
  );
}
function frame(t) {
  const dt = Math.min(0.5, (t - vorher) / 1000);
  vorher = t;
  if (mix.aktiv) {
    spass.hidden=true;
    studio.laut(0);
    if (!musik.paused) musik.pause();
    requestAnimationFrame(frame);
    return;
  }
  perspektive();
  kameraBewegen(dt);
  if (host && modus !== "titel" && läuft() && (!kanal || kanal.status === "connected")) {
    steuer.set(id, richtung());
    for (let d=dt;d>0;d-=.025){
      const schritt=Math.min(.025,d);
      if(modus==="solo" && (aktionZeit-=schritt)<=0){
        botzug(.1);
        aktionZeit+=.1;
      }
      tick(s,feld,steuer,schritt);
      if(modus==="gruppe")ferientakt(s,schritt);
    }
  }
  angebot();
  schilder.length=0;
  for (const el of namen.values()) el.hidden = true;
  bild(s, id, t / 1000, modus === "titel", nameZeigen, sicht, blick, neigung,abstand3D,modus==="solo" && s.phase==="jagd" && s.level===0 && s.sucher===id ? hilfe?.weg : null);
  if (t - pause > 80) {
    aufzeichnen(s);
    hud();
    pause = t;
  }
  requestAnimationFrame(frame);
}
setInterval(() => {
  if (!netzwerk && !kanal) return;
  if (host) {
    if (netzwerk) s.stimme = netzwerk.id;
    if (!läuft() && Date.now() - stand > 3500) {
      info("Warte auf Rückkehr …");
      stand = Date.now();
    }
    if (s.mix) mix.anzeigen(s.mix);
    sende({ stand: s });
  } else if (!ichJetzt()) {
    if (kanal?.status === "connected" || netzwerk?.offen) melden();
  } else sende({ v: richtung() });
  merken();
  if (netzwerk && mikro)
    netzwerk.sprechen(
      s.spieler
        .filter((p) => p.mikro && p.dabei && p.id !== id && !blockiert.has(p.id))
        .map((p) => (p.id === "host" ? s.stimme : p.id))
        .filter(Boolean),
    );
}, 80);
document.addEventListener("visibilitychange", () => {
  vorher = performance.now();
  if (document.hidden) studio.laut(0);
  musizieren();
  ruhe();
  if (document.hidden) lenkungSenden(true);
  if (document.hidden) netzwerk?.stop();
  if (!host) {
    sende({ v: [0, 0] });
    if (!document.hidden) melden();
  }
});
addEventListener("pagehide", (e) => {
  if (!e.persisted) netzwerk?.ende();
});
const gruppenwunsch=new URLSearchParams(location.hash.slice(1)).get("gruppe");
if(!duo&&location.hash==="#meine-gruppe"){
  const g=window.ArcadeGruppen?.ziel();
  history.replaceState(null,"",location.pathname);
  if(!g)location.replace("/spiele");
  else if(g.host)gruppe(null,{code:g.code,kreis:g});
  else gruppe(g.code);
}else if(!duo&&location.hash==="#kreis"){
  history.replaceState(null,"",location.pathname);
  gruppe(null,{neu:true,kreis:{name:look.name+" · Gruppe",logo:0}});
}else if(!duo&&location.hash==="#pokal"){
  history.replaceState(null,"",location.pathname);
  gruppe();
  fest.neu(3,true,false,true);
}else if(!duo&&location.hash==="#stadtStart"){
  try{
    const a=JSON.parse(sessionStorage.getItem("stadtStart"));
    sessionStorage.removeItem("stadtStart");
    if(a && /^[a-f0-9]{32}$/.test(a.code) && Number.isInteger(a.anzahl) && a.anzahl>=2 &&
      (a.anzahl<=12 && window.KoopRaum.titel(a.spiel)) &&
      Array.isArray(a.fehlt))stadtStart=a;
  }catch{}
  history.replaceState(null,"",location.pathname);
  if(stadtStart){
    startspiel=stadtStart.spiel;
    gruppe(null,{code:stadtStart.code});
  }else location.replace("/spiele");
}else if(!duo&&location.search==="?uebernahme=1"&&sessionStorage.getItem("cityFolge")){
  const q=JSON.parse(sessionStorage.getItem("cityFolge"));
  sessionStorage.removeItem("cityFolge");
  history.replaceState(null,"",location.pathname);
  const ziel=q.frei?await adresse(q.key):q.key;
  gruppe(null,q.frei?{key:q.key,code:ziel}:{code:ziel});
  s.gruppenname=q.name;s.logo=q.logo;
  auswahl();
}else if(!duo && ["#party","#stadt"].includes(location.hash)){
  const partyStart=location.hash==="#party";
  history.replaceState(null,"",location.pathname);
  gruppe();
  if(partyStart)fest.neu(5);
  else dialog.close();
}else if(!duo && gruppenwunsch && window.KoopRaum?.titel(gruppenwunsch)){
  startspiel=gruppenwunsch;
  history.replaceState(null,"",location.pathname);
  betreten("titel");
  try{
    if(sessionStorage.getItem("arcadeGruppenstart")===gruppenwunsch){
      sessionStorage.removeItem("arcadeGruppenstart");
      schnell=true;
      oeffentlich();
    }
  }catch{}
}else if(!duo && /^#offen-[a-f0-9]{32}$/.test(location.hash)){
  const ziel=location.hash.slice(1);
  let direkt=false;
  try{
    direkt=sessionStorage.getItem("versteckBeitritt")===ziel.slice(6);
    sessionStorage.removeItem("versteckBeitritt");
  }catch{}
  if(direkt)gruppe(ziel);
  else{
    betreten("titel");
    fenster("Öffentliche Gruppe",text("Dein Spielname ist auf /spiele sichtbar."),
      knopf("Beitreten",()=>gruppe(ziel),true),knopf("Zurück",()=>location.replace("/spiele")));
  }
}else if (!duo && /^#[a-f0-9]{32}$/.test(location.hash)) gruppe(location.hash.slice(1));
else if (!duo) betreten("titel");
else $("status").textContent = "Warte auf den Raum …";
requestAnimationFrame(frame);
