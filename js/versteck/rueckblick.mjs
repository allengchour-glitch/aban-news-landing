import {ebene,etage,zimmer,bereiche} from "./hotel.mjs?v=20";
// Lokale Momentaufnahmen, nur im Ergebnis zugänglich. Keine Chat- oder Profildaten.
import { reise } from "./viertel.mjs?v=10";
import { farbweg } from "./kulisse.mjs?v=10";
import { bezirke, bezirk } from "./werft.mjs?v=8";
import { karte, dinge, hafen, garten } from "./runde.mjs?v=20";
let bilder=[], runde;
export function aufzeichnen(s){
  const key=[s.nr,s.planNr,s.welt].join("/");
  if(key!==runde || s.phase==="platz"){
    bilder=[];
    runde=key;
  }
  if(s.phase!=="jagd" && s.phase!=="ende")return;
  const zeit=s.dauer-s.zeit;
  const zuletzt=bilder.at(-1);
  if(zuletzt?.ende || (s.phase!=="ende" && zuletzt && zeit-zuletzt.zeit<.35))return;
  // Bei vorzeitigem Rundenschluss setzt die Simulation die Restzeit auf null.
  bilder.push({zeit:s.phase==="ende" && zuletzt ? zuletzt.zeit+.1 : zeit,
    ende:s.phase==="ende",punkte:s.spieler.filter(p=>p.dabei).map(p=>({
      id:p.id,og:p.og,x:p.x,z:p.z,form:p.form,aus:p.aus
    }))});
}
export function rueckblick(s,masken){
  const box=document.createElement("details");
  box.className="rueckblick";
  const kopf=document.createElement("summary");
  kopf.textContent="Wo waren die Verstecke?";
  box.append(kopf);
  if(s.phase!=="ende" || !bilder.length){box.hidden=true;return box;}
  box.ontoggle=()=>{
    if(!box.open || box.children.length>1)return;
    const frames=bilder;
    const karteBild=document.createElement("canvas"),grund=document.createElement("canvas");
    const w=640, r=s.radius, mass=w/(r*2+1);
    karteBild.width=karteBild.height=grund.width=grund.height=w;
    const g=grund.getContext("2d"),c=karteBild.getContext("2d");
    const pos=x=>w/2+x*mass;
    g.fillStyle="#0a2637";g.fillRect(0,0,w,w);
    const zonen=s.welt===hafen ? bezirke : reise[s.welt].orte.map((name,i)=>[i,name,farbweg(s.welt,i)]);
    const etagen=karte(s.welt,r,false,s.planNr);
    const untergrund=og=>{
      g.fillStyle="#0a2637";g.fillRect(0,0,w,w);
      for(let i=0;i<4;i++){
        g.save();g.translate(w/2,w/2);g.rotate(-i*Math.PI/2);
        const zone=s.welt===4?[i,bereiche[og][i],zonen[i][2]]:zonen[(i+2*og)%4];
        g.fillStyle=zone[2]+"1d";
        g.beginPath();g.moveTo(0,0);g.lineTo(w/2,-w/2);g.lineTo(-w/2,-w/2);g.fill();
        g.fillStyle=zone[2];g.font="bold 20px system-ui";g.textAlign="center";
        g.fillText(zone[1],0,-w/2+mass+20,155);g.restore();
      }
      if(!og)for(const tor of garten){
        g.strokeStyle="#7ae9ec";g.lineWidth=3;g.beginPath();g.arc(pos(tor.x),pos(tor.z),mass*.32,0,Math.PI*2);g.stroke();
      }
      for(const o of ebene(etagen,{og}).teile){
        g.fillStyle=o.typ<0?"#386077":"#25465c";
        g.fillRect(pos(o.x)-mass*.45,pos(o.z)-mass*.45,mass*.9,mass*.9);
      }
      if(og!==2)for(const d of [-1,1]){
        g.fillStyle=og?"#51fff0":"#ffca41";
        for(let j=0;j<6;j++)g.fillRect(pos(6.5*d)-mass,pos(3.5*d)+(j-2.5)*mass*.62,mass*2,mass*.35);
      }
    };
    let sichtbar;
    const zeit=document.createElement("output"),wahl=document.createElement("select"),regler=document.createElement("input");
    wahl.setAttribute("aria-label","Weg einer Figur anzeigen");
    regler.type="range";regler.min=0;regler.max=frames.length-1;regler.value=regler.max;
    regler.setAttribute("aria-label","Zeitpunkt der Suche");
    const leute=s.spieler.filter(p=>p.dabei).sort((a,b)=>Number(b.id===s.sucher)-Number(a.id===s.sucher));
    for(const p of leute)wahl.add(new Option(p.name+(p.id===s.sucher?" · Suche":""),p.id));
    function zeichnen(){

      const index=Number(regler.value),bild=frames[index],id=wahl.value;
      const og=bild.punkte.find(p=>p.id===id)?.og||0;
      if(sichtbar!==og){untergrund(og);sichtbar=og;}
      c.drawImage(grund,0,0);

      c.lineWidth=5;c.lineJoin="round";c.lineCap="round";
      c.strokeStyle=id===s.sucher?"#ffc351":"#4ce9db";
      c.beginPath();
      let alt;
      for(let i=0;i<=index;i++){
        const p=frames[i].punkte.find(q=>q.id===id);
        if(!p||p.og!==og){alt=null;continue;}
        if(!alt || Math.hypot(alt.x-p.x,alt.z-p.z)>4)c.moveTo(pos(p.x),pos(p.z));
        else c.lineTo(pos(p.x),pos(p.z));
        alt=p;
      }
      c.stroke();
      for(const p of bild.punkte){
        if(p.og!==og)continue;
        c.beginPath();c.arc(pos(p.x),pos(p.z),p.id===id?12:8,0,2*Math.PI);
        c.fillStyle=p.aus?"#ff7567":p.id===s.sucher?"#ffc351":"#4ce9db";
        c.fill();c.lineWidth=p.id===id?4:2;c.strokeStyle=p.id===id?"white":"#071823";c.stroke();
      }
      const art=alt?.aus?"Gefangen":id===s.sucher?"Sucher":masken.get(alt?.form)?.name||dinge[alt?.form]||"–";
      const ort=alt ? " · "+(s.welt===4?zimmer(alt):Math.hypot(alt.x,alt.z)<2.2?"Mitte":zonen[og?bezirk(-alt.x,-alt.z):bezirk(alt.x,alt.z)][1]):"";
      zeit.textContent=Math.round(bild.zeit)+" s · "+etage[og]+" · "+art+ort;
    }
    karteBild.onclick=e=>{
      const rect=karteBild.getBoundingClientRect();
      const x=(e.clientX-rect.left)*w/rect.width,z=(e.clientY-rect.top)*w/rect.height;
      const dist=p=>Math.hypot(pos(p.x)-x,pos(p.z)-z);
      const p=frames[Number(regler.value)].punkte.filter(p=>p.og===sichtbar).reduce((a,b)=>!a||dist(b)<dist(a)?b:a,null);
      if(p && dist(p)<44){wahl.value=p.id;zeichnen();}
    };
    karteBild.setAttribute("aria-label","Rundenkarte. Tippe auf einen Punkt, um den Weg der Figur zu sehen.");
    regler.oninput=wahl.onchange=zeichnen;
    box.append(karteBild,wahl,zeit,regler);
    const legende=document.createElement("p");
    legende.textContent="Gold · Sucher    Türkis · Versteckt    Rot · Gefangen";
    box.append(legende);
    zeichnen();
  };
  return box;
}
