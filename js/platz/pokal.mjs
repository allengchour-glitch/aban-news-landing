// Zwei Vierergruppen. Die beiden Besten jeder Gruppe spielen über Kreuz.
export const laender=['Schweiz','Brasilien','Deutschland','Japan','Argentinien','Marokko','Frankreich','Spanien']
export const staedte=['Rio','Tokio','Dubai','Alpen']
export function pokal(land){
 const teams=[land,...laender.filter(n=>n!==land)]
 for(let i=7;i>1;i--){
  const j=1+Math.floor(Math.random()*i)
  ;[teams[i],teams[j]]=[teams[j],teams[i]]
 }
 return {teams,spiele:[],gegner:1,phase:0,ende:''}
}
export const runde=w=>w.phase<3?'Gruppe A · '+(w.phase+1)+'/3':w.phase===3?'Halbfinale':'Finale'
export function tabelle(w,g){
 const zeilen=w.teams.map((name,i)=>({name,i,pk:0,plus:0,minus:0}))
 for(const [a,b,x,y,r] of w.spiele){
  if(r>=3)continue
  for(const [i,u,v] of [[a,x,y],[b,y,x]]){
   const z=zeilen[i]
   z.plus+=u;z.minus+=v;z.pk+=u>v?3:0
  }
 }
 return zeilen.slice(4*g,4*g+4).sort((a,b)=>b.pk-a.pk||(b.plus-b.minus)-(a.plus-a.minus)||b.plus-a.plus||a.i-b.i)
}
export function verbuchen(w,[x,y]){
 if(w.ende||x===y)return
 const phase=w.phase,n=w.gegner
 w.spiele.push([0,n,x,y,phase])
 function sim(a,b){
  const sieger=Math.random()<.5?a:b
  w.spiele.push([sieger,sieger===a?b:a,3,Math.floor(Math.random()*3),phase])
  return sieger
 }
 if(phase<3){
  const [a,b]=[1,2,3].filter(j=>j!==n)
  sim(a,b);sim(4,n+4);sim(a+4,b+4)
  if(phase<2){w.phase++;w.gegner++;return}
  const A=tabelle(w,0),B=tabelle(w,1),platz=A.findIndex(z=>!z.i)
  if(platz>1){w.ende='Gruppenphase beendet';return}
  w.gegner=B[1-platz].i;w.andere=[A[1-platz].i,B[platz].i]
 }else if(phase===3){
  const finalist=sim(...w.andere)
  if(x<y){w.ende='Im Halbfinale ausgeschieden';return}
  w.gegner=finalist
 }else{w.ende=x>y?'Weltmeister!':'Vizeweltmeister';return}
 w.phase++
}
