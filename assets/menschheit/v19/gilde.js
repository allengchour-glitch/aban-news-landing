// Untermenüs bleiben bei Positions- und Verbindungswechseln aufgeklappt.
export function gemeinschaft({feld,el,gast,server=false,spiel,recht,schritt,dauer,ton,live}){
 const offen=new Set()
 let entwurf='',antwort='',wartet=false
 function abschnitt(art,titel,status){
  const d=el('details'),kopf=el('summary',titel),inhalt=el('div')
  d.className='mwBund';d.dataset.bund=art;d.open=offen.has(art)
  d.ontoggle=()=>{if(d.isConnected)d.open?offen.add(art):offen.delete(art)}
  kopf.append(el('small',status));d.append(kopf,inhalt)
  feld.append(d)
  return inhalt
 }
 function zeichne(){
  // Auch die vorige Stadt verwendet das Freunde-Menü. Erst der neue
  // Spielkern liefert Gilden und kann Dauerbesuche nachrechnen.
  if(spiel()&&!spiel().gilde)return
  for(const d of feld.querySelectorAll('.mwBund:not(.mwServer)'))d.remove()
  const a=dauer.info()
  if(!server&&(!gast||dauer.eingeladen)){
   const d=abschnitt('welt','Dauerwelt',gast?live()?'Live':dauer.fern?'Besuch':'Öffnen':a.url?'Aktiv':'Aus')
   if(gast){
    if(dauer.fern)d.append(el('b',a.weiter?'Die Stadt holt einen Tag je Stunde nach.':'Die Spielleitung hat die Uhr angehalten.'))
    d.append(el('p',live()?'Du bist direkt mit der Stadt verbunden.':
     'Wenn die Spielleitung fehlt, kannst du die letzte Freigabe erkunden und deine Gildenschicht hinterlegen. Die Live-Verbindung kehrt automatisch zurück.'))
    if(!live()&&!a.wartet)d.append(el('button',dauer.fern?'Stand neu laden':'Stadt besuchen',dauer.besuchen))
   }else{
    d.append(el('p','Mit dem zusätzlichen Link können Freunde bei deiner Abwesenheit die Stadt besuchen. Gildenmitglieder dürfen je Auftrag eine Schicht hinterlegen.'))
    d.append(el('p','Die Stadt holt beim Öffnen einen Tag je Stunde nach, höchstens 30 Tage. Pause und offene Entscheidungen halten die Uhr an.'))
    d.append(el('p','Verschlüsselte Kopie für 30 Tage ab dem letzten Abgleich. Die Freigabe verwaltest du auf diesem Gerät.'))
    if(a.url){
     d.append(el('p','Abgleich alle 15 Minuten im Spiel und beim manuellen Speichern. Zuletzt '+new Date(a.seit).toLocaleString('de-DE')+'.'))
     d.append(el('p','Gleiche nach einem Gildenbeitritt und vor dem Verlassen die Stadt ab. Teile dann den Dauerlink.'))
     const s=el('output')
     d.append(el('button','Dauerlink kopieren',async()=>{
      try{await navigator.clipboard.writeText(a.url);s.textContent='Link kopiert'}
      catch{const i=el('input');i.readOnly=true;i.value=a.url;s.replaceChildren(i);i.select()}
     }),s)
    }
    if(!a.wartet){
     d.append(el('button',a.url?'Jetzt abgleichen':'Dauerwelt aktivieren',()=>dauer.sichern('start')))
     if(a.vorhanden)d.append(el('button','Freigabe beenden',()=>dauer.sichern('aus')))
    }
   }
   const s=el('output',a.wartet?'Bitte warten …':a.meldung)
   s.setAttribute('role','status');d.append(s)
  }
  if(!spiel()||gast&&!live()&&!dauer.fern)return
  const g=spiel().gilde()
  const d=abschnitt('gilde','Gilde',g?'Stufe '+g.stufe:gast?'Offen':'Gründen')
  function knopf(text,was,extra=()=>({})){
   const b=el('button',text,async()=>{
    if(wartet)return
    wartet=true;antwort=''
    try{
     const m={art:'gilde',was,...extra()}
     if(g)Object.assign(m,{runde:g.runde,stand:g.stand})
     const r=await schritt(m)
     antwort=r.error||r.text
    }catch{antwort='Der Auftrag ist gerade nicht möglich.'}
    finally{wartet=false;aktuell()}
   })
   b.dataset.gilde=was;b.disabled=wartet;d.append(b)
  }
  if(!g){
   if(gast)d.append(el('p','Die Spielleitung kann hier eine Gilde gründen.'))
   else{
    const name=el('input')
    name.maxLength=24;name.placeholder='Name der Gilde';name.setAttribute('aria-label',name.placeholder)
    name.value=entwurf;name.oninput=()=>{entwurf=name.value}
    d.append(el('p','Gründe eine Gilde für diese Welt. Gemeinsam sammelt ihr Material und verdient Münzen.'),name)
    knopf('Gilde gründen','gruenden',()=>({name:name.value.trim()}))
   }
  }else{
   const leute=g.leute.filter(p=>p.aktiv),ich=g.ich
   d.append(el('h3',g.name),el('p',leute.length+' von 12 Mitgliedern · '+g.fertig+' Aufträge erfüllt'))
   const balken=el('progress')
   balken.max=g.ziel;balken.value=g.stand;balken.setAttribute('aria-label',g.auftrag)
   d.append(el('b',g.auftrag+' · '+g.stand+'/'+g.ziel),balken,el('p','Schicht +2 oder 1 '+g.stoff+' aus dem Rucksack. Nach Abschluss gibt es 3 Münzen plus eine je Punkt.'))
   if(dauer.fern){
    if(ich&&!ich.dienst&&dauer.beleg!==g.runde)knopf('Schicht hinterlegen','dienst')
    else d.append(el('p',ich?'Schicht schon geleistet.':'Du kannst beim nächsten Live-Besuch beitreten.'))
   }else if(!recht())d.append(el('p','Bitte um „Mitbauen erlauben“, um mitzumachen.'))
   else if(!ich)knopf('Gilde beitreten','beitreten')
   else{
    if(!ich.dienst)knopf('Schicht übernehmen','dienst')
    if(g.vorrat)knopf('1 '+g.stoff+' liefern · '+g.vorrat+' dabei','liefern')
    else d.append(el('p','Sammle '+g.stoff+' am ersten Wohnort für weitere Beiträge.'))
    if(ich.lohn)knopf(ich.lohn+' Münzen abholen','lohn')
   }
   for(const p of leute){
    d.append(el('p',p.name+(p.id==='daheim'?' · Leitung':'')+(p===ich?' · Du':'')+' · '+p.punkte+' Punkte'))
    if(!gast&&p!==ich)knopf(p.name+' entlassen','entlassen',()=>({ziel:p.id}))
   }
   if(gast&&ich&&recht())knopf('Gilde verlassen','austreten')
  }
  const s=el('output',antwort);s.setAttribute('role','status');d.append(s)
  ton.zeichne(abschnitt('ton','Sprachchat',ton.status()))
 }
 function aktuell(){
  if(!feld.open)return
  const ab=feld.scrollTop,ende=feld.querySelector('.mwBund:not(.mwServer)')?.previousElementSibling
  zeichne()
  if(ende?.isConnected)ende.after(...feld.querySelectorAll('.mwBund:not(.mwServer)'))
  feld.scrollTop=ab
 }
 return {zeichne,aktuell,wechsel(){entwurf=antwort='';offen.clear()}}
}
