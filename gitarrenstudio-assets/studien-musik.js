/* Die Melodie bleibt in allen vier Rollen dieselbe. Nur Daniels Stimme
   landet in der Tabulatur, der Griffanimation und der Timing-Auswertung. */
(function(g){
  'use strict';
  const A=g.StudienBegleitung;
  const offen=[0,64,59,55,50,45,40];
  // Startlage, Spielweise, Tipp. Die Tonhöhen bleiben auch bei Lagenwechseln erhalten.
  const solo={
    'solo-funkensprung':[5,'Saitenwechsel','Halte die Plektrumspitze dicht an den Saiten. Bereite bei jedem Sprung die neue Saite vor, während die vorige Note noch klingt.'],
    'solo-rauchblau':[3,'Phrasen formen','Spiele die letzten Töne einer Zeile leiser. Atme in den Pausen und lass die nächste Phrase wieder kräftiger beginnen.'],
    'solo-viererwellen':[6,'Vierergruppen','Betone jeden vierten Anschlag leicht. Zähle die Anschläge über die Taktgrenze weiter, auch wenn die Noten unterschiedlich lang sind.'],
    'solo-wendepunkt':[0,'Zieltöne','Höre dem Bass zu. Spiel den ersten Melodieton nach einem Akkordwechsel etwas kräftiger und lass ihn ausschwingen.'],
    'solo-nachbarn':[1,'Enge Tonabstände','Übe zwei benachbarte Melodietöne im Wechsel. Halte beide Fingerspitzen nahe an der Saite, auch wenn nur eine drückt.'],
    'solo-gegenwind':[7,'Dreierakzente','Betone jeden dritten Anschlag, während dein Fuss weiter Viertel schlägt. Der Akzent wandert über den Taktstrich.']
  };
  function griff(midi,lage){
    // In der gewählten Lage zuerst die dünnste erreichbare Saite suchen.
    for(let nr=1;nr<=6;nr++){
      const bund=midi-offen[nr];
      if(bund>=lage&&bund<=12)return {nr,bund,d:bund===0?0:Math.min(4,bund-Math.max(lage,1)+1)};
    }
    throw Error('Melodieton ausserhalb der Lage');
  }
  function soloTakt(u,t,zaehler,wechsel){
    const [lage]=solo[u.id],satz=[];
    const noten=t.melodie.map(([i,midi,dauer],j)=>{
      // In der ersten Lage vermeidet die leere G-Saite vor dem C
      // den Sprung vom fünften Bund der D-Saite zum ersten Bund der H-Saite.
      const {nr,bund,d}=griff(midi,lage===1&&midi===55?0:lage);
      const n=zaehler+j;
      satz.push(d+(n%2?'u':'d'));
      const akzent=u.id==='solo-gegenwind'?n%3===0:u.id==='solo-viererwellen'?n%4===0:
        u.id==='solo-wendepunkt'?wechsel&&j===0:i===0||i===8;
      const leise=u.id==='solo-rauchblau'&&j===t.melodie.length-1;
      return [i,''+nr+bund,leise?.61:akzent?1:.78,dauer];
    });
    return {noten,satz};
  }
  // Die Begleitung erhält eigene Ereignisse. Dadurch lässt sie sich auch
  // allein abspielen, ohne die Bewegungen oder den Mikrofontest zu ändern.
  function begleitspur(t,istSolo,perc,schluss){
    const spur=[];
    const ton=(i,griff,pegel,dauer)=>spur.push({i,griff,pegel,dauer});
    if(!istSolo)for(const [i,midi,dauer] of t.melodie){
      const {nr,bund}=griff(midi,0);
      ton(i,[[nr,bund]],i%4?.78:.94,dauer);
    }
    if(istSolo||perc){
      const bass=A.bass(t.akkord),oben=A.diskant(t.akkord);
      ton(0,[bass],.56,schluss?16:7);
      if(!schluss)ton(8,[bass],.4,6);
      if(schluss)ton(0,oben,.41,16);
      else{
        ton(4,oben,istSolo?.44:.29,3);
        ton(12,oben,istSolo?.36:.24,3);
      }
    }
    return spur;
  }
  function arrangieren(u,lied){
    const perc=u.id.startsWith('perc-'),spiel=solo[u.id];
    const quelle=lied.teile.flatMap(x=>x.takte);
    let zaehler=0;
    const takte=quelle.map((t,index)=>{
      const schluss=index===quelle.length-1;
      const partei=perc?{noten:u.takte[index%2].noten}:spiel?
        soloTakt(u,t,zaehler,t.akkord!==quelle[index-1]?.akkord):A.takt(u,t.akkord,index,schluss);
      zaehler+=t.melodie.length;
      return {...t,...partei,begleitung:begleitspur(t,!!spiel,perc,schluss)};
    });
    const rolle=perc?'Rhythmus':spiel?'Melodie':u.id.startsWith('finger-')?'Zupfmuster':'Akkorde';
    return {...u,id:u.id+'--'+lied.id,lied,rolle,takte,titel:lied.titel,bpm:lied.bpm,tonart:lied.tonart,
      technik:spiel?spiel[1]:u.technik,
      ziel:perc?'Spiele die beiden Rhythmustakte zur Melodie von «'+lied.titel+'». Der Bass markiert die Eins und die Drei.':
        spiel?'Du spielst die Melodie von «'+lied.titel+'». Eine zweite Gitarre begleitet dich mit Bass und Akkorden.':
        'Begleite «'+lied.titel+'» auf der Gitarre. Die Melodie hörst du in der zweiten Stimme. Die Tabs zeigen deinen Part.',
      tipp:perc?u.tipp:spiel?spiel[2]:A.tipp(u),
      fehler:perc?u.fehler:spiel?'Geht ein Ton beim Saitenwechsel verloren? Spiele den Takt bei halbem Tempo und zupfe zuerst nur die beiden Töne am Wechsel.':
        'Wenn der Akkordwechsel stockt, spiele nur den letzten Anschlag vor dem Wechsel und den ersten danach. Lass die Melodie im Ohr weiterlaufen.',
      extra:'Wähle «Ich spiele». Nach vier Klicks hörst du nur die Begleitung. Spiele den Abschnitt zweimal aus dem Gedächtnis und steige nach Pausen pünktlich ein.'};
  }
  g.StudienMusik=Object.freeze({arrangieren});
})(globalThis);
