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
  /* Was Daniel nach dem Zuhören sagt. result und extra kommen aus
     Beatcheck.evaluate, step = Sekunden je Achtel. Das Mikrofon hört nur, wann
     ein Schlag kam: «Aufschlag» meint hier immer den vorgesehenen Schlag.
     Rückgabe: message, stimme (Aufnahme), nextBpm oder langsamer. */
  const mitte=a=>{const s=[...a].sort((x,y)=>x-y),n=s.length;return (s[(n-1)>>1]+s[n>>1])/2};
  function urteil(name,{result,extra=[],step,exact,bpm}){
    const form=muster[name],sagen=(message,mehr={})=>({message,...mehr});
    const gehoert=result.filter(x=>x.kind!=='miss'),n=result.length;
    if(!gehoert.length)return sagen('Ich habe keinen Schlag gehört. Leg das Gerät näher an die Gitarre und schlag kräftiger an.');
    if(gehoert.length<.5*n)return sagen('Ich habe nur '+gehoert.length+' von '+n+' Schlägen gehört. Spiel lauter oder nimm ein langsameres Tempo.',
      {stimme:40,langsamer:Math.max(30,bpm-10)});
    const takte=new Set(result.map(x=>x.index>>3)).size;
    const schlag=i=>form[i%8]==='U'?'Aufschlag':'Abschlag';
    const wo=i=>'«'+zaehlzeit(i%8)+'»';
    const ms=t=>Math.round(Math.abs(t)*1000)+' ms';
    const fehler=result.filter(x=>x.kind!=='ok');
    // Liegt alles gleich weit daneben, stimmt der Rhythmus. Dann ist es oft das Gerät.
    if(gehoert.length>=4&&gehoert.length===n){
      const m=mitte(gehoert.map(x=>x.delta));
      if(Math.abs(m)>exact*.8&&gehoert.every(x=>Math.abs(x.delta-m)<=exact*.6))
        return sagen('Dein Muster ist gleichmässig, liegt aber überall rund '+ms(m)+(m>0?' hinter':' vor')+' dem Klick. '+
          (m>0?'Das kann an Bluetooth-Kopfhörern liegen. Sonst hol etwas früher aus.':'Warte auf den Klick, bevor du schlägst.'),{stimme:m>0?39:38});
    }
    if(!fehler.length){
      const pausen=[...new Set(extra.map(t=>((Math.round(t/step)%8)+8)%8).filter(i=>form[i]==='.'))].sort((a,b)=>a-b);
      if(pausen.length)return sagen('Alle Schläge sitzen. Auf '+pausen.map(wo).join(' und ')+' höre ich aber einen Schlag zu viel. Da schwingt die Hand nur mit, ohne die Saiten zu treffen.',{stimme:37});
      if(extra.length)return sagen('Alle Schläge sitzen. Dazwischen höre ich '+(extra.length===1?'einen weiteren Anschlag':extra.length+' weitere Anschläge')+'. Streif alle Saiten in einem Zug.',{stimme:37});
      return sagen('Alle '+n+' Schläge sitzen im Takt.',bpm<135?{stimme:36,nextBpm:bpm+5}:{});
    }
    // Den schwächsten Platz im Muster nennen: erst die meisten Fehler, dann der frühere Platz.
    const plaetze=new Map();
    for(const x of fehler){
      const k=x.index%8+x.kind,p=plaetze.get(k)||{i:x.index%8,kind:x.kind,liste:[]};
      p.liste.push(x);plaetze.set(k,p);
    }
    const p=[...plaetze.values()].sort((a,b)=>b.liste.length-a.liste.length||(b.kind==='miss')-(a.kind==='miss')||a.i-b.i)[0];
    const ueberall=takte>1&&p.liste.length===takte;
    const text='Der '+schlag(p.i)+' auf '+wo(p.i)+' '+(p.kind==='miss'?'fehlt':'kommt rund '+ms(mitte(p.liste.map(x=>x.delta)))+' zu '+(p.kind==='early'?'früh':'spät'))+
      (takte===1?'':ueberall?' in beiden Takten':' im '+(p.liste[0].index<8?'ersten':'zweiten')+' Takt')+'.';
    // Geht es auf dem «Und» schief und auf der Zählzeit nicht, liegt es am Rückweg der Hand.
    const auf=fehler.filter(x=>form[x.index%8]==='U').length;
    const tipp=p.kind==='miss'?(form[p.i]==='U'?'Streif auf dem Weg nach oben die dünnen Saiten.':'Lass die Hand durchschwingen, auch wenn der Griff noch nicht sitzt.')
      :auf===fehler.length&&auf>1?'Deine Hand kehrt '+(p.kind==='early'?'zu schnell um. Schwing unten weiter aus.':'zu langsam um. Mach die Bewegung kleiner.')
      :p.kind==='early'?'Warte auf den Klick.':'Hol etwas früher aus.';
    const viel=fehler.length>.25*n;
    return sagen(text+' '+tipp+' '+(n-fehler.length)+' von '+n+' Schlägen sitzen.',
      {platz:p.i,stimme:{miss:40,early:38,late:39}[p.kind],langsamer:viel||p.kind==='miss'?Math.max(30,bpm-8):bpm});
  }
  return Object.freeze({muster,zaehlzeit,griff,noten,klang,urteil});
})();
