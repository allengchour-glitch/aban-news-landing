// Kurzer Holzimpuls, metallischer Nachhall und gefiltertes Rollgeräusch.
export function geraeusch(a){
 const buffer=a.createBuffer(1,a.sampleRate,a.sampleRate),daten=buffer.getChannelData(0);
 for(let i=0;i<daten.length;i++)daten[i]=2*Math.random()-1;
 function rauschen(hz,q,loop){
  const o=a.createBufferSource(),f=a.createBiquadFilter(),g=a.createGain();
  o.buffer=buffer;o.loop=loop;f.type='bandpass';f.frequency.value=hz;f.Q.value=q;g.gain.value=0;
  o.connect(f);f.connect(g);g.connect(a.destination);o.start();return {o,f,g:g.gain};
 }
 const rollen=rauschen(290,.8,true);
 return {
  roll(v){rollen.g.setTargetAtTime(Math.min(.11,v*.016),a.currentTime,.035);rollen.f.frequency.value=200+v*48},
  akzent(art,kraft){
   const p={schlag:[2400,.43,.08],bande:[740,.5,.12],wasser:[1180,.62,.48],land:[370,.48,.14],zug:[380,.16,.13],loch:[560,.64,.22],schwung:[730,.25,.16]}[art];
   if(!p)return false;
   const [hz,v,d]=p,t=a.currentTime,{g,f,o}=rauschen(hz,.82,false);
   g.setValueAtTime(.0001,t);g.exponentialRampToValueAtTime(v*(.35+.65*kraft),t+(art==='schwung'?.083:.003));g.exponentialRampToValueAtTime(.0001,t+d);
   f.frequency.exponentialRampToValueAtTime(hz*.31,t+d);o.stop(t+d);
   if(['schlag','bande','loch'].includes(art)){
    for(const [i,n] of (art==='loch'?[331,490,235]:art==='schlag'?[846,1710,323]:[230,417]).entries()){
     const osc=a.createOscillator(),gain=a.createGain(),an=t+i*(art==='loch'?.066:.001);
     osc.frequency.value=n;gain.gain.setValueAtTime(.095/(1+i),an);gain.gain.exponentialRampToValueAtTime(.0001,an+.17);
     osc.connect(gain);gain.connect(a.destination);osc.start(an);osc.stop(an+.19);
    }
   }
   return true;
  }
 };
}
