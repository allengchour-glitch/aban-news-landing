// Nur die frei sichtbare Spielfläche am ersten Tisch. Keine Bildschirmfreigabe.
const felder=["pong","vier-gewinnt","stapel-turm","elfmeter","schlange-duell","auto-rennen"];
export const sichtbar=s=>!!(s.tribuene&&s.mix&&felder.includes(s.mix.key));
export function tribuene(stand,netz,istHost,ich){
  const vorschau=document.createElement("canvas");
  const bild=new Image();
  bild.alt="Live am ersten Tisch";
  bild.style.cssText="display:block;width:100%;max-height:42dvh;object-fit:contain;border-radius:14px";
  bild.hidden=true;
  let runde;
  function platz(){
    runde=stand().mix?.id;
    bild.hidden=true;
    bild.removeAttribute("src");
    return bild;
  }
  function sehen(m){
    if(m.live===runde&&runde===stand().mix?.id&&bild.isConnected&&!stand().mix.paar.includes(ich())&&
       typeof m.bild==="string"&&m.bild.length<14000&&m.bild.startsWith("data:image/jpeg;base64,")){
      bild.src=m.bild;
      bild.hidden=false;
    }
  }
  setInterval(()=>{
    const s=stand(),m=s.mix;
    if(!m||!istHost()||!sichtbar(s)||document.hidden)return;
    const gaeste=s.spieler.filter(p=>p.dabei&&!m.paar.includes(p.id));
    if(!gaeste.length)return;
    const frame=document.querySelector("html>iframe:not([inert])");
    const doc=frame?.contentDocument;
    if(!doc||doc.location.pathname.replace(/\.html$/,"")!=="/minispiele/"+m.key)return;
    const quelle=doc.querySelector("canvas");
    if(!quelle?.width||!quelle.height)return;
    const faktor=240/Math.max(quelle.width,quelle.height);
    vorschau.width=Math.round(quelle.width*faktor);
    vorschau.height=Math.round(quelle.height*faktor);
    vorschau.getContext("2d").drawImage(quelle,0,0,vorschau.width,vorschau.height);
    const bild=vorschau.toDataURL("image/jpeg",.46);
    if(bild.length<14000)for(const p of gaeste)netz()?.an(p.id,{live:m.id,bild});
  },350);
  return {platz,sehen};
}
