/* Zweite Akustikgitarre. Jede Stimme benutzt die Aufnahmen aus akustik.js.
   Die Taktnummer bleibt auch beim Sprung oder Wiederholen eines Teils erhalten. */
window.Konzertspuren = (() => {
  'use strict';
  // Bass, Wechselbass, drei singende Saiten. Fehlende Halbtöne kommen von der jeweiligen Nachbarsaite.
  const griff = {
    C:[48,43,52,55,60], G:[43,47,50,55,59], Am:[45,40,52,57,60],
    F:[41,48,53,57,60], Dm:[50,45,53,57,62], D:[50,45,57,62,66],
    Em:[40,47,52,55,59], E:[40,47,56,59,64], B7:[47,42,57,59,63]
  };
  const song = new Map();
  function satz(ids,stil,folge) {
    for (const id of ids.split(' ')) song.set(id,{stil,folge:folge.split(' ')});
  }
  satz('abendlied','ballade','C Dm Am G C Dm Am G F Dm G C');
  satz('saints','swing','C G C C C C C G C C C F C G C');
  satz('freude freudebeat','folk','C G C G C G C G/C');
  satz('entchen','folk','C C F C F C F C G C');
  satz('haenschen','folk','C G C G C G C C G G C C C G C C');
  satz('funkel sternbeat','ballade','C F/G F/C G/C G G G G C F/G F/C G/C');
  satz('glocken','folk','C C C C F F/C C/G G C C C C F F/C G C');
  satz('jakobbeat','folk','C C C C G/C G/C C C');
  satz('limone','swing','C Dm C G/C C Dm C G/C Am G F G C Dm C/G C');
  satz('bahnsteig','ballade','C G Am F C G C F Am Em C G C G C/G C');
  satz('hinterhof','swing','C Dm G C C Dm G C Am Dm G G C Dm G C');
  satz('feuerfalter','flamenco','E F Dm Dm/E E F Dm Dm/E G F G G E F Dm E');
  satz('prisma','funk','C Dm G C C Dm G C C Dm G C Am G F G C Dm G C');
  satz('segelflug','rock','Em F G Em Em F G Em Em F G Em Am G F G Am C Am Dm Em F G Em');
  satz('funkenflug','rock','Em G Em G C F G C C F G C C F Am C C Am G G Am F Em C Am G G C C F G C C F G Em Em G G C');
  satz('kupferregen','swing','Am Am C G Am C Am F Em G Am C Am F G Am C F G G Am C Am F Em G Am C C G C Am');
  satz('lichtermeer','ballade','Em Am D Em Em Am D Em Em Am D Em Am Am G Em D D Am Em Em Am D Em Em Am D Em Em Am D Em');
  satz('nachtfahrt','funk','Em Em C D Em Em Am Am D D Em Em Em Em Am Am D D Em Em Am G C D Am G D B7 Em Em Am Am D D Em Em Em Em Em Em');
  satz('dreimal','folk','Em C G D Em C G D Am C G D Em C D Em');
  satz('garage','rock','Em G D Em Em G D C Em G D C Am C D Em');
  satz('holzsaiten','funk','Am Am Em G Am Am Em G Am C Em G Am C Em G F Em G Am');
  satz('pflaesterli','swing','Am Dm G C Am Dm G C Am Dm G C F Dm G C');
  satz('achtkanten','funk','Em Em Am Em Em G Am D Em G Am D C Am D B7 Em Am B7 Em');
  satz('stomp auftritt','rock','Em');
  satz('ufer rauch','ballade','Em');
  satz('insel','reggae','Em');
  satz('weidenweg','folk','Em');
  satz('tintenblau','funk','Em');
  const griffe = {E:'Em', A:'Am', D:'D'};
  const partitur = s => s.konzert || song.get(s.id);
  const hat = s => !!partitur(s);

  function akkorde(s,k) {
    const {folge}=partitur(s);
    const teile = (folge[k.nr-1] || folge[0]).split('/');
    // Der gespielte Griff hat Vorrang. Ein Wechsel auf drei teilt den Takt.
    const mitte = k.muster.length/2;
    const a=griffe[k.muster.slice(0,mitte).match(/[EAD]/)?.[0]] || teile[0];
    const b=griffe[k.muster.slice(mitte).match(/[EAD]/)?.[0]] || teile[1] || a;
    return [a,b];
  }
  function name(s,k) {
    return hat(s) ? [...new Set(akkorde(s,k))].join(' → ').replace(/B7/g,'H7') : '';
  }

  function plan(s,karte) {
    if (!hat(s)) return null;
    const {stil}=partitur(s);
    const steps=s.steps||8;
    const anzahl=s.teile.reduce((sum,t)=>sum+t.mal*t.takte.length,0);
    return karte.flatMap(k=>{
      const halbe=akkorde(s,k);
      const slots=Array.from({length:steps},()=>[]);
      const dicht=/[EAD]/.test(k.muster);
      const dynamik = (dicht ? .72 : 1) * (k.teil===0 ? .93 : 1);
      // Zeiten und Längen in Vierteln, Fingerabstand in Sekunden.
      function zupf(zeit,saite,pegel,dauer,abstand=0) {
        const i=Math.round(zeit*steps/4);
        const note=griff[halbe[zeit<2?0:1]][saite];
        const grenze = zeit<2 && halbe[0]!==halbe[1] ? 2 : 4;
        const luft = k.muster[i]==='.' ? 1 : .86;
        slots[i].push({note,level:pegel*dynamik*luft,dur:Math.min(dauer,grenze-zeit),delay:abstand});
      }
      const bass=(t,wechsel=false,l=1.55)=>zupf(t,wechsel && halbe[0]===halbe[1]?1:0,.50,l);
      function griffzug(t,l,auf=false,pegel=.24){
        const reihe=auf?[4,3,2]:[2,3,4];
        reihe.forEach((n,i)=>zupf(t,n,pegel*(1-i*.095),l,.005+i*(auf?.009:.014)));
      }
      const antwort=k.nr%2===0;
      if (k.nr===anzahl && !/[KTNSgX0-6EAD]/.test(k.muster.slice(steps/2+1))) {
        bass(0,false,3.9);
        griffzug(0,3.9,false,.29);
      } else if (stil==='ballade') {
        bass(0); zupf(.5,2,.30,1.4); zupf(1,3,.29,1.5);
        if (!antwort || k.teil>0) zupf(1.5,4,.20,1.15);
        bass(2,true);
        zupf(2.5,antwort?4:2,.30,1.35);
        zupf(3,3,.25,.90);
        if (!antwort) zupf(3.5,2,.23,.47);
      } else if (stil==='latin' || stil==='flamenco') {
        bass(0,false,1.35);
        griffzug(stil==='latin' ? .5 : 0,.46);
        griffzug(1.5,.45,true,.22);
        bass(2,true,1.3);
        if (stil==='flamenco') griffzug(2,.64,false,.30);
        griffzug(antwort?3:2.5,.5,true);
        if(!antwort) griffzug(3.5,.39,false,.18);
      } else if (stil==='funk') {
        bass(0,false,.72);
        griffzug(.5,.23,true);
        bass(1.5,true,.42);
        if (antwort) griffzug(2,.31);
        bass(2.5,false,.42);
        griffzug(steps===16 && !antwort?3.25:3.5,.24,true,.26);
      } else if (stil==='swing') {
        const off=steps===12?2/3:.5;
        bass(0); griffzug(1,.52);
        if (!antwort) zupf(1+off,2,.26,.34);
        bass(2,true); griffzug(3,.49,true);
        if (antwort) zupf(3+off,3,.22,.31);
      } else if (stil==='reggae') {
        bass(0,false,.73); bass(1.5,true,.43); bass(2,false,1.27);
        zupf(3.5,1,.39,.44);
      } else if (stil==='rock') {
        bass(0,false,.93); zupf(.5,1,.29,.45); griffzug(1,.75);
        bass(2,true,.92); griffzug(3,.65);
        if (!antwort) griffzug(3.5,.40,true,.18);
      } else {
        bass(0); griffzug(1,.85); bass(2,true); griffzug(3,.85,true);
      }
      return slots;
    });
  }

  async function vorschau(s,{onDone,signal}) {
    const alle=Stuecke.ablauf(s);
    const strophe=alle.findIndex(k=>/strophe|refrain/i.test(s.teile[k.teil].name));
    const von=Math.max(0,strophe);
    const karte=alle.slice(von,von+Math.min(4,Math.floor(15*s.bpm/240)));
    const dauer=karte.length*240/s.bpm;
    let aktiv=!signal.aborted;
    const stop=()=>{
      if(!aktiv) return;
      aktiv=false;
      signal.removeEventListener('abort',stop);
      Sound.stop();
    };
    if(!aktiv) return {stop,dauer};
    signal.addEventListener('abort',stop,{once:true});
    const fertig=()=>{ if(aktiv) onDone(); };
    try{
      const ok=await Sound.start({pattern:karte.map(k=>k.muster).join(''),bpm:s.bpm,
        steps:s.steps||8,arrangement:plan(s,karte),onDone:fertig});
      if(!ok) fertig();
    }catch(e){ stop(); throw e; }
    return {stop,dauer};
  }
  return Object.freeze({hat,plan,name,vorschau});
})();
