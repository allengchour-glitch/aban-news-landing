/* Schlagmuster für ganze Akkorde mit dem Plektrum. Reine Rechnung: ein Takt
   hat acht Achtel, D = Abschlag, U = Aufschlag, Punkt = Hand schwingt nur mit.
   Auf der Zählzeit geht die Hand ab, auf dem «Und» auf. */
window.Schlagmuster=(()=>{
  'use strict';
  const muster=Object.freeze({schlag:'D.......',viertel:'D.D.D.D.',achtel:'DUDUDUDU',pop:'D.DU.UDU'});
  const zaehlzeit=i=>(i>>1)+1+(i%2?' und':'');
  const saiten=tab=>Array.from(tab,(f,j)=>[6-j,f==='x'?null:+f]).filter(([,f])=>f!==null);
  // Der Aufschlag streift nur die dünnen Saiten, höchstens vier.
  function griff(tab,auf){
    const alle=saiten(tab);
    return auf?alle.filter(([nr])=>nr<=4).reverse():alle;
  }
  /* tabs: ein Griff je Takt, zeit: Sekunden je Viertel. Jede Saite klingt, bis
     sie wieder angeschlagen wird oder der Griff wechselt. */
  function noten(tabs,zeit,name){
    const form=muster[name],liste=[];
    if(!form)return liste;
    tabs.forEach((tab,takt)=>{
      for(let i=0;i<8;i++){
        if(form[i]==='.')continue;
        const auf=form[i]==='U',g=griff(tab,auf);
        const pegel=auf?.66:i===0?1:i===4?.9:.82;
        liste.push({zeit:(takt*4+i/2)*zeit,takt,achtel:i,auf,griff:g,pegel,plektrum:true,
          strich:{von:g[0][0],bis:g[g.length-1][0],auf}});
      }
    });
    const ende=tabs.length*4*zeit;
    liste.forEach((n,k)=>{
      n.enden={};
      for(const [nr] of n.griff){
        const naechster=liste.slice(k+1).find(m=>m.takt!==n.takt||m.griff.some(([s])=>s===nr));
        n.enden[nr]=Math.min(naechster?naechster.zeit:ende,n.zeit+(name==='schlag'?2.7*zeit:3.5));
      }
      n.bis=Math.max(...Object.values(n.enden));
    });
    return liste;
  }
  // Was zur Zeit t klingt: je Saite der letzte Durchgang des Plektrums.
  function klang(liste,t){
    const an=new Map();
    for(const n of liste){
      if(n.zeit>t)break;
      n.griff.forEach(([nr,bund],i)=>{
        const alter=t-n.zeit-.015*i;
        if(alter>=0&&t<n.enden[nr])an.set(nr,{nr,bund,alter,kraft:n.pegel});
      });
    }
    return [...an.values()].filter(k=>k.alter<1.2);
  }
  return Object.freeze({muster,zaehlzeit,griff,noten,klang});
})();
