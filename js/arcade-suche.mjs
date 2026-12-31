// Erst nach einem bewussten Tipp eine öffentliche Gruppe betreten oder öffnen.
import {raeume,passend,beitreten} from "./versteck/oeffentlich.mjs?v=27";
export async function suchen(spiel,taste){
  if(taste.disabled)return;
  const dialog=taste.closest("dialog");
  if(!dialog?.open)return;
  const vorher=taste.textContent;
  taste.disabled=true;
  taste.textContent="Suche läuft …";
  let abbruch=false;
  const ende=()=>{abbruch=true};
  dialog?.addEventListener("close",ende,{once:true});
  try{
    const frei=passend(await raeume(),spiel);
    if(abbruch||!dialog?.open)return;
    if(frei)return beitreten(frei.id);
    sessionStorage.setItem("arcadeGruppenstart",spiel);
    location.assign("/versteck#gruppe="+encodeURIComponent(spiel));
  }catch{
    if(!abbruch)location.assign("/spiele?suche="+encodeURIComponent(spiel));
  }finally{
    dialog?.removeEventListener("close",ende);
    taste.disabled=false;taste.textContent=vorher;
  }
}
