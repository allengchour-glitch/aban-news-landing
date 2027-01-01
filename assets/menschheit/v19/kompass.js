import {teamruf} from './teamruf.js?v=5141cbba8246'

// Ortsdaten bleiben im privaten WebRTC-Raum. Der Gastgeber vergibt Nummern
// und Namen. Empfänger können keine Position für einen anderen Gast setzen.
const arten={karte:'Blick',figur:'Stadt',ego:'Ego',innen:'Im Haus',geschichte:'Kampagne',pause:'Pausiert'}
const fahrten=['Küstenblitz','Wellenflug','Leuchtturm']
const taetigkeiten={holz:'Sammelt Holz',stein:'Bricht Stein',erz:'Schürft Erz',fasern:'Sammelt Fasern',korb:'Sammelt',pflege:'Pflegt',gruss:'Grüßt',suppe:'Kocht',lesen:'Liest',werk:'Arbeitet'}
const runde=x=>Math.round(10*x)/10
const grenze=(x,a,b)=>Math.max(a,Math.min(b,x))
const gastNr=i=>Number.isInteger(i)&&i>=1&&i<=4
const titel=p=>p.nr?p.name+' · '+p.nr:p.name
const knopf=(text,klick)=>{
 const b=document.createElement('button')
 b.type='button';b.textContent=text;b.onclick=klick
 return b
}
export function pruefeOrt(o){
 if(!o||!Number.isInteger(o.city)||o.city<0||o.city>4095||typeof o.art!=='string'||!Object.hasOwn(arten,o.art))return null
 const {city,art,x,y,z}=o
 if(art==='geschichte'&&x==null||!['karte','ego','figur','geschichte'].includes(art))return {city,art}
 if(![x,y,z].every(n=>Number.isFinite(n)&&Math.abs(n)<=20000))return null
 const ort={city,art,x:runde(x),y:runde(y),z:runde(z)}
 if(art!=='karte'){
  if(Number.isFinite(o.a)&&Math.abs(o.a)<=7)ort.a=runde(o.a)
  if(Number.isFinite(o.boden)&&Math.abs(y-o.boden)<3)ort.boden=runde(o.boden)
  if((art==='ego'||art==='figur')&&Number.isInteger(o.pferd)&&o.pferd>=0&&o.pferd<6&&Number.isInteger(o.hof)&&o.hof>=0&&o.hof<36){
   ort.pferd=o.pferd;ort.hof=o.hof;ort.galopp=o.galopp===true
  }
  if((art==='ego'||art==='figur')&&ort.pferd==null&&Number.isInteger(o.boot)&&o.boot>=1&&o.boot<=3&&Number.isInteger(o.hof)&&o.hof>=0&&o.hof<36){
   ort.boot=o.boot;ort.hof=o.hof
  }
  if((art==='figur'||art==='ego')&&ort.pferd==null&&!ort.boot&&Number.isInteger(o.raum)&&o.raum>=1&&o.raum<=10255)ort.raum=o.raum
  // Der Platz im Wagen folgt der bestätigten Spielernummer. Nur der
  // Fahrgeschäftstyp wird zusätzlich zur normalen Position übertragen.
  if(city===0&&(art==='figur'||art==='ego')&&ort.pferd==null&&!ort.boot&&ort.raum==null&&
     Number.isInteger(o.park)&&o.park>=0&&o.park<fahrten.length&&x>=208&&x<=354&&z>=2816&&z<=2849&&y>=5&&y<=42)
   ort.park=o.park
  if(city===0&&(art==='figur'||art==='ego')&&ort.pferd==null&&!ort.boot&&ort.raum==null&&ort.park==null&&
     Number.isInteger(o.auto)&&o.auto>=0&&o.auto<=3&&Number.isInteger(o.hof)&&o.hof>=0&&o.hof<36&&
     x>=200&&x<=1000&&z>=2150&&z<=2805&&y>=5&&y<9&&ort.a!=null){
   ort.auto=o.auto;ort.hof=o.hof;if(o.auto>0&&o.taxi===true)ort.taxi=true
  }
  if(city===0&&['figur','ego'].includes(art)&&ort.pferd==null&&!ort.boot&&ort.raum==null&&ort.park==null&&ort.auto==null&&
    x>=198&&x<=1002&&z>=2140&&z<=2810&&y>=-9&&y<=19&&Number.isInteger(o.linie)&&o.linie>=0&&o.linie<4&&
    Number.isInteger(o.takt)&&o.takt>=0&&o.takt<[130279,167504,99496,179476][o.linie]&&Number.isInteger(o.offset)&&o.offset>=0&&o.offset<[130279,167504,99496,179476][o.linie]&&
    typeof o.steuer==='boolean'&&Number.isInteger(o.tempo)&&o.tempo>=0&&o.tempo<=[1900,1100,2200,1200][o.linie]){
   const {linie,takt,offset,tempo,steuer}=o
   Object.assign(ort,{linie,takt,offset,tempo,steuer})
  }
  // Nur Bilddaten. Ein Handgriff gibt keinerlei Bau- oder Sammelauftrag.
  const h=o.hand
  if((art==='ego'||art==='figur')&&ort.pferd==null&&!ort.boot&&h&&
     ['holz','stein','erz','fasern','korb','pflege','gruss','suppe','lesen','werk'].includes(h.art)&&Number.isInteger(h.t)&&h.t>=0&&h.t<=100&&
     typeof h.bau==='boolean'&&typeof h.ablegen==='boolean'&&(!h.ablegen||h.bau)){
   ort.hand={art:h.art,t:h.t,bau:h.bau,ablegen:h.ablegen}
  }
  if(Number.isSafeInteger(o.id)&&o.id>=0&&o.id<1e9){
   ort.id=o.id
   if(Number.isInteger(o.k)&&o.k>=0&&o.k<4)ort.k=o.k
  }
 }
 return ort
}
export function auswahl(alle,ich){
 const gesehen=new Set(),liste=[]
 if(!Array.isArray(alle)||alle.length>5)return liste
 for(const p of alle){
  if(!p||p.nr===ich||gesehen.has(p.nr)||!(p.nr===0||gastNr(p.nr))||typeof p.name!=='string')continue
  gesehen.add(p.nr)
  const stil=typeof p.stil==='string'&&/^[0-9]{12}$/.test(p.stil)?{stil:p.stil}:{}
  const spur=Number.isSafeInteger(p.spur)&&p.spur>0?{spur:p.spur}:{}
  liste.push({...stil,...spur,parzelle:Number.isInteger(p.parzelle)&&p.parzelle>=0&&p.parzelle<36?p.parzelle:undefined,nr:p.nr,name:p.name.trim().slice(0,24)||(p.nr?'Gast':'Gastgeber'),ort:pruefeOrt(p.ort)})
 }
 return liste
}
const meter=m=>m>=1000?(m/1000).toFixed(1).replace('.',',')+' km':Math.round(m)+' m'
// Bei gleicher Position übereinander stapeln. Auch hinter der Kamera
// bleibt die Richtung auf dem Bildschirm, unabhängig von der Zoomstufe.
export function anordnung(q,w,h,belegt,bord=h){
 const klein=h<500,halb=klein?51:58
 const links=halb+8,rechts=w-links,oben=klein?81:143,unten=Math.max(oben,Math.min(bord-30,h-(klein?81:160)))
 const da=q?.visible&&q.x>=links&&q.x<=rechts&&q.y>=oben+27&&q.y<=unten+27
 const a=q?.winkel||0,dx=Math.sin(a),dy=-Math.cos(a)
 const s=Math.min((rechts-links)/2/(Math.abs(dx)||.0001),(unten-oben)/2/(Math.abs(dy)||.0001))
 const x=da?q.x:q?w/2+dx*s:links
 const y=da?q.y-27:q?(oben+unten)/2+dy*s:oben
 const frei=(x,y)=>belegt.every(p=>Math.abs(p.x-x)>halb*2+2||Math.abs(p.y-y)>=42)
 let ort
 for(const sx of [x,links,rechts,w/2]){
  if(ort)break
  for(const d of [0,1,-1,2,-2,3,-3,4,-4]){
   const sy=grenze(y+d*45,oben,unten)
   if(frei(sx,sy)){ort={x:sx,y:sy};break}
  }
 }
 ort??={x,y}
 belegt.push(ort)
 return {...ort,innen:!!da,gedreht:da?Math.atan2(q.x-ort.x,ort.y-q.y):a}
}

export function kompass({gast,server=false,liste,spiel,kanal,sende,name,menue,mitbauen}){
 const schild=new Map(),raum=document.createElement('div')
 raum.id='mwOrte';raum.setAttribute('role','group');raum.setAttribute('aria-label','Mitspieler auf der Karte')
 let ich=0,uhr,letztes='',zeit=0,empfangen=0,gruppe=[],tafel
 const rufe=teamruf({gast,liste,spiel,kanal,sende,menue,mitbauen,ich:()=>ich,gruppe:()=>gruppe,pruefeOrt,knopf,meter})
 function springe(nr){
  const p=gruppe.find(p=>p.nr===nr)
  if(p?.ort?.x==null||gast&&Date.now()-empfangen>10000)return
  document.getElementById('mwRaum')?.close()
  spiel()?.zeigeOrt?.(p.ort)
 }
 function entferne(){
  if(raum.isConnected||gruppe.length)spiel()?.mitspieler?.([])
  raum.remove();raum.replaceChildren();schild.clear();gruppe=[]
  if(tafel)tafel.replaceChildren()
 }
 function ende(){
  rufe.ende()
  clearInterval(uhr);uhr=null;ich=zeit=empfangen=0;letztes=''
  entferne()
 }
 function male(){
  const g=spiel()
  if(!g?.peilung)return
  if(!gruppe.length)return entferne()
  g.mitspieler?.(gruppe)
  const ziel=document.querySelector('#muehlbach.mbStadt[open]')||document.body
  if(raum.parentElement!==ziel)ziel.append(raum)
  const belegt=[],jetzt=new Set()
  const bord=ziel.classList.contains('swAnBord')?ziel.querySelector('.swBord')?.getBoundingClientRect().top:undefined
  for(const p of gruppe){
   jetzt.add(p.nr)
   let el=schild.get(p.nr)
   if(!el){
    const b=knopf('',()=>springe(p.nr)),pfeil=document.createElement('i'),wer=document.createElement('strong'),info=document.createElement('small')
    pfeil.setAttribute('aria-hidden','true')
    b.dataset.nr=p.nr
    b.append(pfeil,wer,info);raum.append(b)
    el={b,pfeil,wer,info};schild.set(p.nr,el)
   }
   const {b,pfeil,wer,info}=el
   const o=p.ort,stadt=o&&g.stadtname(o.city)
   const q=stadt&&o.x!=null?g.peilung(o):null
   const was=stadt?o.linie!=null?['S1','T2','U3','B4'][o.linie]+(o.steuer?' · Fahrdienst':' · Fahrgast'):o.raum>=8000&&o.raum<8576?'Wohnung':o.raum>=8600&&o.raum<8744?'Fabrik':o.raum>=9800&&o.raum<9820?'Bahnhof':o.taxi?'Taxi':o.auto!=null?o.auto?'Fährt Auto':'Fahrschule':o.raum>=9700&&o.raum<=9704?['Flughafen Nordkap','Hotel Morgenrot','Hotel Seeglas','Hafenstadion','Korbhalle'][o.raum-9700]:o.raum===9600?'Sonnenarkaden':o.raum===9601?'Gartenpassage':o.park!=null?fahrten[o.park]:o.hand?.bau?'Baut':o.hand?taetigkeiten[o.hand.art]:o.raum?'Im Haus':o.boot?(o.boot===1?'Rudert':'Segelt'):o.pferd!=null?'Reitet':arten[o.art]:'Verbindet …'
   const text=q?was+' · '+meter(q.meter):stadt?o.x==null?was:stadt:was
   const a=anordnung(q,innerWidth,innerHeight,belegt,bord||innerHeight)
   const ziel=!!stadt&&o.x!=null
   const label=titel(p)+' · '+(stadt?stadt+' · ':'')+text+(ziel?' · Auf Karte zeigen':'')
   if(wer.textContent!==titel(p))wer.textContent=titel(p)
   if(info.textContent!==text)info.textContent=text
   b.setAttribute('aria-label',label);b.title=label;b.disabled=!ziel
   b.style.transform='translate('+Math.round(a.x)+'px,'+Math.round(a.y)+'px) translate(-50%,-50%)'
   b.classList.toggle('mwImBild',a.innen)
   pfeil.hidden=!q
   pfeil.style.transform='rotate('+a.gedreht+'rad)'
   if(tafel?.isConnected){
    let zeile=tafel.querySelector('[data-ort="'+p.nr+'"]')
    if(!zeile){
     const reihe=document.createElement('div')
     zeile=knopf('',()=>springe(p.nr));zeile.dataset.ort=p.nr
     const mit=knopf('Folgen',()=>{
      const person=gruppe.find(o=>o.nr===p.nr)
      if(!person)return
      document.getElementById('mwRaum')?.close()
      if((person.ort?.linie!=null||person.ort?.park!=null)&&spiel()?.mitfahren)return spiel().mitfahren(person.nr)
      spiel()?.laufen?.('folge',{nr:person.nr,spur:person.spur})
     })
     mit.dataset.folgen=p.nr
     reihe.append(zeile,mit);tafel.append(reihe)
    }
    const mit=zeile.nextElementSibling
    mit.hidden=!g.laufen||!ziel||o.raum!=null||!!o.boot||!['ego','figur'].includes(o.art)||g.ort().city!==o.city
    if(!mit.hidden){
     const fahrt=(o.linie!=null||o.park!=null)&&g.mitfahren
     const label=fahrt?'Mitfahren':'Folgen'
     if(mit.textContent!==label)mit.textContent=label
     mit.setAttribute('aria-label',fahrt?'Mit '+titel(p)+' mitfahren':titel(p)+' folgen')
    }
    const beschriftung=titel(p)+' · '+(stadt||'')+' · '+text+(ziel?'\u00a0→':'')
    if(zeile.textContent!==beschriftung)zeile.textContent=beschriftung
    zeile.disabled=!ziel
   }
  }
  rufe.marke(raum,belegt,bord||innerHeight,anordnung)
  for(const [nr,e] of schild)if(!jetzt.has(nr)){
   e.b.remove();schild.delete(nr)
   tafel?.querySelector('[data-ort="'+nr+'"]')?.parentElement?.remove()
  }
 }
 function takt(){
  const g=spiel()
  if(!g?.ort)return
  const nun=Date.now(),ort=pruefeOrt(g.ort())
  // Ein gestauter Zustandsversand erhält Vorrang. Bei Stillstand genügt
  // ein Lebenszeichen alle drei Sekunden. Keine zusätzlichen Serverzugriffe.
  let d
  if(gast){
   if(!server&&!ich||!kanal()?.open)return
   if(nun-empfangen>10000)for(const p of gruppe)p.ort=null
   d={t:'ort',ort,figur:g.figur?.()}
  }else{
   const alle=[{nr:0,name:name(),ort,stil:g.figur?.()?.stil}]
   for(const p of liste.values())alle.push({nr:p.nr,spur:p.spur,name:p.name,stil:p.stil,ort:nun-p.gesehen<10000?p.ort:null})
   gruppe=auswahl(alle,0)
   d={t:'orte',alle}
  }
  const text=JSON.stringify(d)
  if(text!==letztes||nun-zeit>=3000){
   let ok=true
   for(const c of gast?[kanal()]:liste.keys()){
    if(!c?.open||c.bufferSize>20||c.dataChannel?.bufferedAmount>400000||!sende(c,d))ok=false
   }
   if(ok){letztes=text;zeit=nun}
  }
  male()
 }
 return {
  ...rufe,
  anmelden(nr){ich=gastNr(nr)?nr:0},
  gastort(p,d,figur){
   const nun=Date.now()
   if(nun-p.gesehen<90)return
   const ort=pruefeOrt(d)
   if(ort?.auto!=null){
    const h=spiel()?.state().world.cities[ort.city]?.heime?.find(h=>h.id===p.heim)
    if(h?.nr!==ort.hof||(ort.auto===0?![1,2].includes(h?.schein):h?.auto!==ort.auto)){
     delete ort.auto;delete ort.hof
    }
   }
   if(ort?.boot){
    const h=spiel()?.state().world.cities[ort.city]?.heime?.find(h=>h.id===p.heim)
    if(h?.nr!==ort.hof||h?.boot?.stufe!==ort.boot){delete ort.boot;delete ort.hof}
   }
   if(ort?.pferd!=null){
    const h=spiel()?.state().world.cities[ort.city]?.heime?.find(h=>h.id===p.heim)
    if(!h||h.nr!==ort.hof||h.pferd!==ort.pferd){
     delete ort.pferd;delete ort.hof;delete ort.galopp
    }
   }
   if(ort){
    const f=spiel()?.pruefeFigur?.(figur)
    if(f){p.name=f.name;p.stil=f.stil}
    p.ort=ort;p.gesehen=nun
   }
  },
  empfang(alle){
   if(!server&&!ich||Date.now()-empfangen<65)return
   const neu=auswahl(alle,ich)
   if(!server&&!neu.some(p=>p.nr===0))return
   gruppe=neu;empfangen=Date.now()
   return neu.find(p=>p.nr===0)?.name
  },
  abgleich(){
   if(gast?!kanal()?.open:!liste.size)return ende()
   if(!spiel()?.ort)return
   letztes=''
   if(!uhr)uhr=setInterval(takt,180)
   takt()
  },
  liste(){
   tafel=document.createElement('section');tafel.className='mwOrtsliste'
   return tafel
  },
  ende
 }
}
