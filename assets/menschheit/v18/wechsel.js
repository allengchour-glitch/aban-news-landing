import {leseStand,schreibeStand,geschafft,folgen,merkzettel} from './stand.js'

// Die Stadt bleibt im Hauptfenster. Der zweite Renderer lebt nur während der Geschichte.
export function stadtmenue({duo,zurueck,fehler,bereit}){
 const speicher=(()=>{try{return localStorage}catch{return merkzettel()}})()
 let ansicht='simulation',blatt,laden,geht=false
 const stand=werte=>schreibeStand(speicher,{...leseStand(speicher),...werte})
 const stadt=()=>window.menschheitSpiel
 async function belohnen(){
  if(duo.gast||!stadt())return
  const alle=geschafft(speicher),neu=(leseStand(speicher).lohn||[]).filter(k=>alle.includes(k))
  if((neu.length||alle.length)&&stadt().lohn({alle,neu,folgen:folgen(speicher)})&&neu.length)stand({lohn:[]})
 }
 function heim(){
  if(!blatt)return
  clearTimeout(laden)
  const fenster=blatt.querySelector('iframe')
  try{fenster.contentWindow.menschheitSpiel?.sichern()}catch{}
  blatt.close();blatt.remove();blatt=null
  stadt().ruhe(false)
  stadt().ausGeschichte()
  stand({zuletzt:ansicht})
  belohnen()
  duo.publish()
  if(history.state?.geschichte)history.back()
 }
 addEventListener('popstate',()=>{if(blatt)heim()})
 function kampagne(ort){
  if(blatt||geht||duo.gast)return
  const rahmen=document.createElement('dialog'),bild=document.createElement('iframe')
  const text=document.createElement('strong'),taste=document.createElement('button')
  blatt=rahmen
  rahmen.id='mwGeschichte'
  rahmen.setAttribute('aria-label','Deine Kampagne')
  bild.title='Das Feuer von Feuerhain'
  text.textContent='Das Geschichtenfeuer wird entzündet …'
  taste.textContent='Zurück zur Stadt'
  taste.onclick=heim
  rahmen.addEventListener('cancel',e=>{e.preventDefault();heim()})
  if(ort){rahmen.style.setProperty('--x',ort[0]+'px');rahmen.style.setProperty('--y',ort[1]+'px')}
  window.menschheitMenue={
   spiel:'kampagne',zurueck:heim,
   bereit(){
    if(blatt!==rahmen)return
    clearTimeout(laden);text.remove();taste.remove();bild.focus()
   },
   lohn(nr){
    const alt=leseStand(speicher)
    stand({lohn:[...alt.lohn||[],nr]})
   }
  }
  stadt().ruhe(true)
  duo.publish()
  stand({zuletzt:'kampagne'})
  history.pushState({geschichte:true},'',location.href)
  bild.src='/assets/menschheit/v18/geschichte'
  rahmen.append(bild,text,taste);document.body.append(rahmen)
  rahmen.showModal()
  laden=setTimeout(()=>{text.textContent='Die Kampagne lädt noch. Deine Stadt wartet auf dich.'},18000)
 }
 return {
  spiel:ansicht,kampagne,fehler,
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
