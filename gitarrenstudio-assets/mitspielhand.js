/* Eine Medienuhr für beide Hände, Saiten und Körper. Kein eigener Timer:
   Pause, Zeitlupe und Sprünge ergeben am selben Zeitpunkt dieselbe Pose. */
window.MitspielHand=(()=>{
  'use strict';
  const grad=x=>Math.max(0,Math.min(1,x));
  function lage(k){
    if(k?.haltung)return lage(k.haltung);
    if(k?.art==='griff')return window.GriffTrainer?.form(k.name);
    if(k?.art==='schlag'&&/^[KTNSX]$/.test(k.code))return 'M';
    if(k?.art!=='ton'||!Number.isInteger(k.saite)||k.saite<1||k.saite>6)return null;
    return window.Links?.einzel?.(k.saite,k.bund);
  }
  function schlag(k){
    if(k?.art==='schlag')return k.code;
    if(k?.art==='griff')return (k.auf?['v','a','d']:['V','A','D'])[[...k.tab].findIndex(b=>b!=='x')];
    return null;
  }
  function bewegung(k,n,seit,bis){
    const jetzt=schlag(k),dann=schlag(n),intervall=seit+bis;
    if(k?.art==='ton'){
      const verbunden=n?.art==='ton'&&intervall<=.52;
      if(verbunden)return Rechts.zupfen({string:k.saite,wechsel:k.wechsel,nextString:n.saite,nextWechsel:n.wechsel},grad(seit/intervall),1);
      const dauer=Math.min(.33,intervall*(dann?.67:.50));
      if(seit<dauer)return Rechts.zupfen({string:k.saite,wechsel:k.wechsel,zu:dann,bis},grad(seit/dauer),1);
    }
    if(n?.art==='ton'){
      const anlauf=Math.min(.17,intervall*(jetzt?.40:.5));
      if(bis<anlauf)return Rechts.zupfen({string:n.saite,wechsel:n.wechsel,von:jetzt,seit,vorlauf:bis/anlauf},0,1);
    }
    return Rechts.pose(jetzt,dann,seit,bis);
  }
  function saiten(k,seit){
    const spur={saiten:Array(6).fill(0),bund:Array(6).fill(0)},klang=[];
    function ton(nr,bund,alter,solo){
      if(alter<0)return;
      spur.bund[nr-1]=bund;
      spur.saiten[nr-1]=Math.max(.28,Math.exp(-3*alter));
      if(alter<.66)klang.push({nr,bund,alter,solo,kraft:k.pegel??1});
    }
    if(k?.art==='ton')ton(k.saite,k.bund,seit,true);
    if(k?.art==='griff'){
      let versatz=0;
      const reihe=Spieltechnik.griff(k);
      if(k.auf)reihe.reverse();
      for(const [nr,bund] of reihe){
        ton(nr,bund,seit-versatz,false);
        versatz+=.015;
      }
    }
    if(k?.art==='schlag'&&/[SX]/.test(k.code)&&seit<.22)klang.push({nr:6,alter:seit,stumm:true,slap:k.code==='S'});
    return {spur,klang};
  }
  // Die Augen gehen zum nächsten Griff. Der Schulterimpuls folgt
  // zeitversetzt. In den längeren Pausen kann die Haltung nachgeben.
  function ausdruck(k,n,seit,bis,accent){
    const griff=n&&bis<.32?n:k;
    const ort=griff?.art==='schlag'?-.58:griff?.art==='ton'?1-.078*griff.bund:.79;
    const luft=grad((seit-.23)/.48)*grad((bis-.12)/.47);
    const anlauf=grad(1-bis/.26);
    const weg=n&&k&&lage(k)!==lage(n)?Math.min(1,Math.abs((k.bund??2)-(n.bund??2))/3+.28):0;
    return {ort,gewicht:1-luft,gruppe:1-luft,atmen:luft,anlauf,
      spannung:anlauf*weg,impuls:accent*(k?.art==='ton'?.18:.66)-.28*anlauf};
  }
  function oeffnen(element){
    const platz=window.Handbild?.griffplatz(element);
    if(!platz)return null;
    let blick='lehrer',offen=true;
    function kamera(wert){if(['lehrer','links','rechts','ich'].includes(wert))blick=wert}
    function zeige(k,zeit,jetzt,o={}){
      if(!offen)return false;
      kamera(o.blick);
      const form=lage(o.halten||k),aktiv=form?k:null,vor=jetzt<zeit;
      const ziel=vor?aktiv:lage(o.danach)&&Number.isFinite(o.wechsel)?o.danach:null;
      const ab=vor?null:aktiv;
      const seit=ab?jetzt-zeit:10,bis=ziel?Math.max(.0001,(vor?zeit:o.wechsel)-jetzt):10;
      // Bei bekannten Noten vor dem Anschlag umgreifen. Ein Live-Treffer
      // erhält denselben kurzen Anlauf ab dem Zeitpunkt der Erkennung.
      const weg=Math.abs(((vor?o.vorher:ab)?.bund??2)-(ziel?.bund??2));
      const dauer=Math.min(o.anlauf||(weg>=5?.26:.18),(seit+bis)*.62);
      const neu=ziel&&bis<dauer;
      const von=vor?lage(o.vorher)||'R':form||'R',nach=neu?(vor?form:lage(ziel)):von;
      const mix=neu?grad(1-bis/dauer):1;
      const anschlag={before:schlag(ab),after:schlag(ziel),since:seit,until:bis};
      const hand=bewegung(ab,ziel,seit,bis);
      const u=seit/.078,accent=u*Math.exp(1-u)*Math.min(1,ab?.pegel??1);
      const koerper={bewegung:ausdruck(ab,ziel,seit,bis,accent),time:jetzt,motionTime:jetzt,beat:jetzt,accent,stress:accent*.55,
        solo:!(o.halten||aktiv)?.haltung&&(o.halten||aktiv)?.art==='ton'&&(blick==='links'||blick==='ich'),
        playing:!!aktiv,idle:!aktiv,ziel:aktiv?.art==='schlag'?-.52:.79,continuous:true,
        snap:Rechts.snap(anschlag.before,anschlag.after,seit,bis)};
      platz.zeichnen({blick,von,nach,mix,...saiten(ab,seit),spiel:{hand,anschlag,koerper},
        tippen:blick==='rechts'?null:o.tippen,fokus:o.fokus||(ab?.haltung?ab.saite:0)});
      return !!aktiv;
    }
    function schliessen(){if(offen)platz.freigeben();offen=false}
    return {zeige,kamera,schliessen};
  }
  return Object.freeze({oeffnen,lage});
})();
