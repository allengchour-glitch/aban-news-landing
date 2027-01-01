// Kurzer Holzimpuls, metallischer Nachhall und gefiltertes Rollgeräusch.
export function geraeusch(a){
 const buffer=a.createBuffer(1,a.sampleRate,a.sampleRate),daten=buffer.getChannelData(0);
 for(let i=0;i<daten.length;i++)daten[i]=2*Math.random()-1;
 function rauschen(hz,q,loop){
  const o=a.createBufferSource(),f=a.createBiquadFilter(),g=a.createGain();
  o.buffer=buffer;o.loop=loop;f.type='bandpass';f.frequency.value=hz;f.Q.value=q;g.gain.value=0;
  o.connect(f);f.connect(g);g.connect(a.destination);o.start();return {o,f,g:g.gain};
 }
 function resonanz(hz,ziel,pegel,dauer,start=a.currentTime){
  const o=a.createOscillator(),g=a.createGain();
  o.frequency.setValueAtTime(hz,start);o.frequency.exponentialRampToValueAtTime(ziel,start+dauer);
  g.gain.setValueAtTime(0,start);g.gain.linearRampToValueAtTime(pegel,start+.003);
  g.gain.exponentialRampToValueAtTime(.0001,start+dauer);
  o.connect(g);g.connect(a.destination);o.start(start);o.stop(start+dauer+.01);
 }
 let stufe=0,zuletzt=0;
 const rollen=rauschen(290,.8,true);
 return {
  spannen(k){
   const neu=Math.floor(k/10),t=a.currentTime;
   if(neu>stufe&&t-zuletzt>.052){
    resonanz(440+neu*47,350+neu*44,.042,.072);
    if(neu===10)resonanz(1330,1320,.036,.19);
    zuletzt=t;
   }
   stufe=neu;
  },
  roll(v,belag){
   const eis=belag==='eis',sand=belag==='sand';
   rollen.g.setTargetAtTime(Math.min(sand?.16:eis?.065:.11,v*.016),a.currentTime,.035);
   rollen.f.frequency.setTargetAtTime((eis?1420:sand?580:200)+v*(eis?107:48),a.currentTime,.045);
  },
  akzent(art,kraft){
   const jetzt=a.currentTime;
   if(art==='schlag'){
    resonanz(310+kraft*55,104,.06+.16*kraft,.068);
    resonanz(3250,2810,.04+.042*kraft,.036);
   }else if(art==='bande'){
    resonanz(205+Math.random()*25,131,.11,.1);
   }else if(art==='wasser'){
    for(let i=0;i<6;i++)resonanz(280+Math.random()*320,980+Math.random()*470,.036,.095,jetzt+i*.047);
   }else if(art==='loch'){
    for(const [j,hz] of [659,831,988,1318].entries()){
     resonanz(hz,hz,.058,.58,jetzt+.19+j*.084);
     resonanz(hz*2.01,hz*2,.017,.24,jetzt+.19+j*.084);
    }
   }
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
