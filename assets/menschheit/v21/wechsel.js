import {leseStand,schreibeStand,geschafft,folgen,merkzettel} from '../v22/stand.js?v=5b8b2737f43b'

// Alte Kapitelstände einmal der zuerst geöffneten Stadt zuordnen.
export function stadtmenue({duo,zurueck,fehler,bereit,slot}){
 const speicher=(()=>{try{return localStorage}catch{return merkzettel()}})()
 let ansicht='simulation',geht=false
 const stand=werte=>schreibeStand(speicher,{...leseStand(speicher),...werte})
 const stadt=()=>window.menschheitSpiel
 function alteGeschichte(){
  try{
   if(speicher.getItem('menschheit.altstadt')!==slot)return null
   return JSON.parse(speicher.getItem('menschheit-kampagne-altsteinzeit'))
  }catch{return null}
 }
 function belohnen(){
  if(duo.gast||!stadt()||stadt().stadtbilder()?.film)return
  try{
   if(!speicher.getItem('menschheit-kampagne-altsteinzeit'))return
   if(!speicher.getItem('menschheit.altstadt'))speicher.setItem('menschheit.altstadt',slot)
   if(!alteGeschichte())return
  }catch{return}
  const alle=geschafft(speicher),neu=(leseStand(speicher).lohn||[]).filter(k=>alle.includes(k))
  if((neu.length||alle.length)&&stadt().lohn({alle,neu,folgen:folgen(speicher)})&&neu.length)stand({lohn:[]})
 }
 return {
  spiel:ansicht,alteGeschichte,fehler,
  bereit(){bereit();belohnen()},
  stand:werte=>{if(!duo.gast)stand(werte)},
  wechsle(art){ansicht=art;if(!duo.gast)stand({zuletzt:art})},
  async zurueck(){
   if(geht)return
   geht=true
   try{
    if(duo.gast||await stadt().sichern()||confirm('Die Stadt konnte nicht gespeichert werden. Trotzdem zurück zum Hauptmenü?'))zurueck()
   }finally{geht=false}
  }
 }
}
