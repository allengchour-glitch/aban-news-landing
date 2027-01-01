// Die Runde läuft beim Gastgeber. Gastgeräte senden nur die gewünschte Aktion.
export const welten=[
 ['Zürich','Limmatquai','Enge','Altstadt','Zürichberg','Oerlikon','Seefeld','Wiedikon','Altstetten'],
 ['Dubai','Marina','The Palm','Deira','Jumeirah','Creek','Downtown','Business Bay','Jebel Ali'],
 ['New York','SoHo','Queens','Brooklyn','Midtown','Chelsea','Tribeca','Harlem','Battery Park'],
 ['Tokio','Ginza','Shibuya','Akihabara','Asakusa','Ueno','Shinjuku','Roppongi','Odaiba'],
 ['Alpen','Talstation','Bergsee','Alpweide','Gipfel','Gletscher','Chaletdorf','Felsenpass','Sonnental'],
 ['Tropen','Korallenriff','Lagune','Palmenstrand','Atoll','Sonnenbucht','Kap','Mangroven','Perleninsel'],
 ['Venedig','Rialto','San Marco','Lido','Murano','Dorsoduro','Burano','Castello','Cannaregio'],
 ['Nova','Helix','Orbit','Zenit','Aurora','Pulsar','Elysium','Kosmos','Solaria']
]
export const modi=['Blitz','Schnellspiel','Klassisch','Rangduell','Team 2 : 2','Endlos']
export const namen=['Lou','Kai','Nova','Milo','Ada','Rio']
export const farben=['#59ead0','#ff8667','#ffcf61','#cb99ff','#7dbaff','#ffa9db']
export const stufen=['Bauland','Haus','Hotel','Hochhaus']
export const ziele=['3 verschiedene Viertel','2 Hotels oder höher','3 Häuser oder höher','2 Geschäfte','2 Nachbargrundstücke','2.400 flüssig']
export const zufall=n=>Math.floor(Math.random()*n)
const typen=['Hafen','Wohnpark','Markt','Villa','Büro','Quartier','Börse','Park','Mall','Bahnhof','Ufer','Loft','Börse','Garten','Bank','Boulevard','Büro','Residenz','Promenade','Markthalle','Stadtpark','Museum','Galerie','Penthouse']
export const frei=i=>![0,6,9,12].includes(i)
export const titel=(s,i)=>frei(i)?welten[s.welt][1+Math.floor(i/3)]+' · '+typen[i]:typen[i]
export const wert=(s,i)=>Math.round((140+35*((i*7+s.welt*3)%6))*(s.kurs+(s.bahn&&Math.abs(i-9)<=4?25:0))/100)
export const bau=q=>95+q.level*70
export const eigen=(s,id)=>s.land.filter(q=>q.id===id)
export const team=(s,a,b)=>a===b||s.modus===4&&a%2===b%2
export function vermoegen(s,id){
 const p=s.leute[id]
 return p.geld-p.kredit+eigen(s,id).reduce((sum,q)=>sum+wert(s,q.i)+[0,95,260,495][q.level],0)
}
export function neu(welt,modus,liste,felder=18){
 const auftraege=ziele.map((_,i)=>i)
 return {welt,modus,limit:[6,12,30,15,16,0][modus],runde:1,zug:0,phase:'wurf',kurs:100,bahn:false,projekt:[],wuerfel:0,schritt:0,
  land:typen.slice(0,felder===24?24:18).map((_,i)=>({i,id:-1,level:0})),
  leute:liste.map((name,id)=>({name,id,geld:1000,kredit:0,pos:0,schutz:false,ziel:auftraege.splice(zufall(auftraege.length),1)[0],bonus:false,aus:false})),
  log:['Startkapital 1.000 pro Person'],rev:0}
}
function notiz(s,t){s.log.unshift(t);s.log.length=Math.min(18,s.log.length)}
export const dran=s=>s.gebot?.wer??s.deal?.an??s.zug
function bonus(s,p){
 if(p.bonus||p.aus)return
 const l=eigen(s,p.id)
 if([new Set(l.map(q=>Math.floor(q.i/3))).size>=3,l.filter(q=>q.level>=2).length>=2,l.filter(q=>q.level>0).length>=3,l.filter(q=>[2,4,8,14,16,19,22].includes(q.i)).length>=2,l.some(q=>s.land[q.i+1]?.id===p.id),p.geld>=2400][p.ziel]){
  p.geld+=300;p.bonus=true;notiz(s,p.name+' erfüllt den Auftrag · +300')
 }
}
export function rang(s){
 const gruppen=s.modus===4?[[0,2],[1,3]]:s.leute.map(p=>[p.id])
 return gruppen.map(ids=>({ids,name:ids.map(i=>s.leute[i].name).join(' + '),wert:ids.reduce((sum,i)=>sum+vermoegen(s,i),0)})).sort((a,b)=>b.wert-a.wert)
}
function naechster(s){
 const p=s.leute[s.zug]
 if(p.geld<0){
  if(eigen(s,p.id).length||!p.kredit&&!p.leih){s.phase='schuld';return}
  p.aus=true;notiz(s,p.name+' scheidet aus')
 }
 if(s.leute.filter(x=>!x.aus).every((x,i,a)=>team(s,x.id,a[0].id))){s.phase='ende';return}
 do{
  s.zug=(s.zug+1)%s.leute.length
  if(!s.zug){
   if(s.limit&&s.runde>=s.limit){s.phase='ende';return}
   s.runde++
   s.kurs=Math.max(70,Math.min(155,s.kurs+zufall(17)-8))
  }
 }while(s.leute[s.zug].aus)
 s.phase='wurf';s.leih=false;s.handelt=false;s.gebaut=false
}
function ankunft(s,p){
 const i=p.pos,q=s.land[i]
 s.phase='plan'
 if(i===0){p.geld+=90;notiz(s,'Hafendividende +90')}
 else if(i===9){
  p.geld+=s.bahn?160:60;notiz(s,s.bahn?'Expresszug +160':'Bahnhof +60')
 }else if(!frei(i)){
  const ereignis=zufall(4)
  if(ereignis<2){
   s.kurs=ereignis?Math.min(155,s.kurs+25):Math.max(70,s.kurs-20)
   notiz(s,(ereignis?'Bauboom':'Krise')+' · Markt '+s.kurs+' %')
  }else if(ereignis===2){p.geld+=175;notiz(s,'Stadtförderung +175')}
  else if(p.schutz){p.schutz=false;notiz(s,'Versicherung zahlt Reparatur')}
  else{p.geld-=150;notiz(s,'Sturmschaden −150')}
 }else if(q.id===-1)s.phase='kauf'
 else if(!team(s,p.id,q.id)){
  const miete=Math.round(wert(s,i)*.22+[0,55,150,300][q.level]+(eigen(s,q.id).some(r=>Math.abs(r.i-i)===1)?40:0))
  p.geld-=miete;s.leute[q.id].geld+=miete;notiz(s,p.name+' zahlt '+miete+' an '+s.leute[q.id].name)
 }else notiz(s,'Heimvorteil · keine Miete')
}
function bieten(s,id,ja){
 const a=s.gebot
 if(ja){a.preis+=25;a.hoch=id}else a.raus.push(id)
 for(let k=1;k<=s.leute.length;k++){
  const j=(id+k)%s.leute.length,p=s.leute[j]
  if(!p.aus&&j!==a.hoch&&!a.raus.includes(j)&&p.geld>=a.preis+25){a.wer=j;return}
 }
 if(a.hoch!==-1){
  s.land[a.i].id=a.hoch;s.leute[a.hoch].geld-=a.preis;notiz(s,s.leute[a.hoch].name+' ersteigert für '+a.preis)
 }else notiz(s,'Keine Gebote')
 delete s.gebot;s.phase='plan'
}
export function aktion(s,id,art,i,an,preis){
 if(s.phase==='ende'||dran(s)!==id)return false
 const p=s.leute[id],q=s.land[p.pos],obj=Number.isInteger(i)&&s.land[i]
 if(s.gebot){
  if(art!=='pass'&&!(art==='bieten'&&p.geld>=s.gebot.preis+25))return false
  bieten(s,id,art==='bieten')
 }else if(s.deal){
  const d=s.deal
  if(art==='ja'&&p.geld>=d.preis){
   p.geld-=d.preis;s.leute[s.zug].geld+=d.preis;s.land[d.i].id=id;notiz(s,'Verkauft an '+p.name+' · '+d.preis)
  }else if(art==='nein')notiz(s,'Angebot abgelehnt')
  else return false
  delete s.deal
 }else if(art==='wurf'&&s.phase==='wurf'){
  s.wuerfel=zufall(6)+1;s.schritt++
  p.pos+=s.wuerfel
  if(p.pos>=s.land.length){p.pos-=s.land.length;p.geld+=240-p.kredit;p.kredit=0;notiz(s,'Hafen +240 · Kredit verrechnet')}
  notiz(s,p.name+' → '+titel(s,p.pos))
  ankunft(s,p)
 }else if(art==='kaufen'&&s.phase==='kauf'&&p.geld>=wert(s,p.pos)){
  const kosten=wert(s,p.pos);q.id=id;p.geld-=kosten;s.phase='plan';notiz(s,p.name+' kauft für '+kosten)
 }else if(art==='auktion'&&s.phase==='kauf'){
  s.gebot={wer:id,hoch:-1,preis:25,raus:[],i:p.pos};bieten(s,id,false)
 }else if(art==='kredit'&&!p.kredit&&!s.leih){
  p.geld+=300;p.kredit=345;s.leih=true;notiz(s,'Kredit +300 · Rückzahlung 345 am Hafen')
 }else if(art==='verkauf'&&obj?.id===id){
  p.geld+=Math.floor((wert(s,i)+[0,95,260,495][obj.level])*.7);obj.level=0;obj.id=-1;notiz(s,'An die Stadt verkauft')
 }else if(art==='handel'&&obj?.id===id&&!s.handelt&&Number.isInteger(an)&&s.leute[an]&&!s.leute[an].aus&&!team(s,id,an)&&Number.isInteger(preis)&&preis>=25&&preis<=5000){
  s.handelt=true;s.deal={an,i,preis}
 }else if(art==='bau'&&obj?.id===id&&obj.level<3&&!s.gebaut&&p.geld>=bau(obj)){
  p.geld-=bau(obj);obj.level++;s.gebaut=true;notiz(s,stufen[obj.level]+' · '+titel(s,i))
 }else if(art==='schutz'&&!p.schutz&&p.geld>=45){
  p.geld-=45;p.schutz=true;notiz(s,'Sturmschutz aktiv')
 }else if(art==='zug'&&!s.bahn&&!s.projekt.includes(id)&&p.geld>=100){
  p.geld-=100;s.projekt.push(id)
  if(s.projekt.length>=2){s.bahn=true;for(const j of s.projekt)s.leute[j].geld+=120;notiz(s,'Express eröffnet · Bahnhofviertel +25 %')}
  else notiz(s,'Express · ein Investor fehlt')
 }else if(art==='weiter'&&['plan','schuld'].includes(s.phase))naechster(s)
 else return false
 s.leute.forEach(x=>bonus(s,x));s.rev++;return true
}
export function bot(s){
 const id=dran(s),p=s.leute[id],l=eigen(s,id)
 if(s.deal)return p.geld>s.deal.preis+90&&s.deal.preis<=wert(s,s.deal.i)+s.land[s.deal.i].level*120?['ja']:['nein']
 if(s.gebot)return [s.gebot.preis+25<wert(s,s.gebot.i)&&p.geld>=s.gebot.preis+25?'bieten':'pass']
 if(s.phase==='wurf')return ['wurf']
 if(s.phase==='kauf')return [p.geld>=wert(s,p.pos)+70?'kaufen':'auktion']
 if(p.geld<0){
  if(!p.kredit&&!s.leih)return ['kredit']
  if(l.length)return ['verkauf',l[0].i]
 }
 const q=l.find(q=>q.level<3&&p.geld>=bau(q)+180)
 if(q&&!s.gebaut)return ['bau',q.i]
 if(!s.bahn&&s.runde>1&&!s.projekt.includes(id)&&p.geld>360)return ['zug']
 return ['weiter']
}
