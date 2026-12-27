/* Einstimmige Melodien, lokal und abschnittsweise. Unsichere Stellen bleiben leer. */
window.MelodieOhr = (() => {
  'use strict';
  const saiten = [64, 59, 55, 50, 45, 40];
  const namen = ['C', 'Cis', 'D', 'Es', 'E', 'F', 'Fis', 'G', 'As', 'A', 'B', 'H'];

  // Die Lage für die ganze Folge planen. Offene Saiten erlauben den Lagenwechsel.
  function tabulatur(toene) {
    let vorher = [];
    for (const ton of toene) {
      const wege = [];
      saiten.forEach((leer,i) => {
        const fret = ton.midi - leer, string = i+1;
        if (fret < 0 || fret > 19) return;
        let aufwand = vorher.length ? Infinity : 0, von;
        for (const p of vorher) {
          const weg = fret && p.fret ? Math.abs(p.fret-fret) : 0;
          const sprung = Math.abs(p.string-string);
          const kosten = p.kosten + .42*sprung + Math.max(0,sprung-1)*.45 +
            weg*.18 + Math.max(0,weg-3)*.6;
          if (kosten < aufwand) { aufwand=kosten; von=p; }
        }
        wege.push({fret,string,von,kosten:aufwand+fret*.12+Math.max(0,fret-4)*.18});
      });
      vorher = wege;
    }
    if (!vorher.length) return;
    let weg = vorher.reduce((a,b) => a.kosten < b.kosten ? a : b);
    for (let i=toene.length-1; i>=0; i--) {
      const ton = toene[i];
      ton.string = weg.string;
      ton.fret = weg.fret;
      ton.name = namen[ton.midi%12] + (Math.floor(ton.midi/12)-1);
      weg = weg.von;
    }
  }

  function analyse(buffer, startSeconds=0, endSeconds=buffer?.duration) {
    const rate = buffer?.sampleRate;
    if (!Number.isFinite(rate) || rate < 4000 || rate > 192000 ||
        !Number.isFinite(startSeconds) || !Number.isFinite(endSeconds) ||
        typeof buffer.getChannelData !== 'function') return [];
    const l = buffer.getChannelData(0), r = buffer.numberOfChannels>1 ? buffer.getChannelData(1) : null;
    const start = Math.max(0,startSeconds), ende = Math.min(endSeconds,start+8,l.length/rate);
    const anfang = Math.ceil(start*rate), schritt = Math.max(1,Math.round(rate/6000));
    const n = Math.floor((Math.floor(ende*rate)-anfang)/schritt), sr = rate/schritt;
    if (n < sr*.065) return [];

    // Tiefpass vor der verringerten Abtastrate, dann Gleichanteil entfernen.
    const x = new Float32Array(n), energie = new Float64Array(n+1);
    let alt=0, tief=0, spitze=0;
    for (let i=0, j=anfang; i<n; i++) {
      let sum=0;
      for (let k=0; k<schritt; k++, j++) sum+=r ? (l[j]+r[j])*.5 : l[j];
      const wert=sum/schritt, y=(alt+wert)*.5;
      alt=wert;
      tief+=.045*(y-tief);
      x[i]=y-tief;
      energie[i+1]=energie[i]+x[i]*x[i];
      spitze=Math.max(spitze,Math.abs(x[i]));
    }
    if (!(spitze>.0003)) return [];
    const fenster=Math.round(sr*.048), sprung=Math.round(sr*.011);
    const min=Math.floor(sr/1030), max=Math.ceil(sr/79);
    const kurve=new Float32Array(max+2), grenze=fenster*Math.max(1e-8,spitze*spitze*.00006);
    const produkte=new Float64Array(max+2);
    function ton(a) {
      const b=a+fenster, leistung=energie[b]-energie[a];

      // Normierte Autokorrelation. Die erste tragfähige Spitze ist die Grundperiode.
      for (let k=min-1; k<=max+1; k++) {
        let sum=produkte[k];
        if (a===0) {
          for (let j=a; j<b-k; j++) sum+=x[j]*x[j+k];
        } else {
          for (let j=a-sprung, i=b-k-sprung; j<a; j++, i++)
            sum+=x[i]*x[i+k]-x[j]*x[j+k];
        }
        produkte[k]=sum;
        kurve[k]=2*sum/(energie[b-k]-energie[a]+energie[b]-energie[a+k]);
      }
      if (leistung<grenze) return 0;
      let beste=0;
      for (let k=min; k<=max; k++) if (kurve[k]>beste) beste=kurve[k];
      const schwelle=Math.max(.85,.92*beste);
      for (let k=min; k<=max; k++) {
        const v=kurve[k], davor=kurve[k-1], danach=kurve[k+1];
        if (v<davor || v<=danach) continue;
        const delta=.5*(davor-danach)/(davor+danach-2*v);
        if (v+.25*(danach-davor)*delta<schwelle) continue;
        const periode=k+delta, midi=Math.round(69+12*Math.log2(sr/periode/440));
        if (midi<40 || midi>83) return 0;
        // Gemeinsame Perioden eines Mehrklangs sind kein gespielter Grundton.
        const omega=2*Math.PI/periode, faktor=2*Math.cos(omega);
        let p=0,q=0;
        for (let j=a; j<b; j++) { const u=x[j]+faktor*p-q; q=p; p=u; }
        if (2*(p*p+q*q-faktor*p*q)<(midi<44 ? .006 : .04)*leistung*fenster) return 0;
        return midi;
      }
      return 0;
    }
    const frames=[];
    for (let a=0; a+fenster<=n; a+=sprung) frames.push(ton(a));
    const roh=[];
    let i=0;
    while (i<frames.length) {
      const midi=frames[i], von=i++;
      if (!midi) continue;
      let treffer=1;
      while (i<frames.length) {
        if (frames[i]!==midi) {
          if (frames[i+1]===midi) i++;
          else if (!frames[i] && !frames[i+1] && frames[i+2]===midi) i+=2;
          else break;
        }
        treffer++; i++;
      }
      if (treffer<3 || (treffer===3 && i-von>treffer)) continue;
      let time=start+von*sprung/sr, end=Math.min(ende,start+((i-1)*sprung+fenster)/sr);
      if (ende-end<sprung/sr) end=ende;
      const vor=roh[roh.length-1];
      if (vor && vor.end>time) time=vor.end=(time+vor.end)/2;
      roh.push({time,end,midi});
    }
    // Direkt beim Zupfen kann die Oktave für einen Augenblick überwiegen.
    for (let j=roh.length-2; j>=0; j--) {
      const t=roh[j], folge=roh[j+1];
      if (t.end-t.time<.069 && folge.time-t.end<.02 && Math.abs(t.midi-folge.midi)===12) {
        folge.time=t.time;
        roh.splice(j,1);
      }
    }
    const toene=[];
    for (const ton of roh) {
      const p=toene[toene.length-1], a=Math.round((ton.time-start)*sr), b=Math.round((ton.end-start)*sr);
      const leistung=(energie[Math.min(b,n)]-energie[a])/(b-a);
      // Am Ende eines ausklingenden Akkords ist oft eine Saite dominant.
      // Ohne Einsatz nach einer längeren unklaren Passage keinen Ton erfinden.
      if (a>=fenster*2 && (!p || ton.time-p.end>.065)) {
        const davor=energie[a-fenster]-energie[a-2*fenster];
        const danach=energie[Math.min(n,a+fenster)]-energie[a];
        if (davor>grenze && danach<davor*1.15) {
          if (p && ton.midi===p.midi && ton.time-p.end<.45) p.end=ton.end;
          continue;
        }
      }
      if (p && ton.time-p.end<.065) {
        // Ein schwächerer Oktavsprung beim Abklingen ist häufig der zweite Teilton.
        const oktave=p.end-p.time>.35 && ton.midi===p.midi+12 && leistung<(energie[a]-energie[Math.max(0,a-fenster)])*.75/fenster;
        if (ton.midi===p.midi || oktave) {
          p.end=ton.end; continue;
        }
      }
      toene.push(ton);
    }

    // Zwei Anschläge derselben Note an der kurzen Energielücke trennen.
    const getrennt=[];
    for (const ton of toene) {
      const w=Math.round(Math.max(.007,1/(440*2**((ton.midi-69)/12)))*sr);
      const bis=Math.round((ton.end-start-.065)*sr);
      for (let j=Math.round((ton.time-start+.065)*sr); j<bis; j+=Math.round(sr*.002)) {
        const vorher=energie[j]-energie[j-w], nachher=energie[j+w]-energie[j];
        if (nachher<3*vorher || energie[j+3*w]-energie[j+w]<4*vorher || nachher<grenze*w/fenster) continue;
        const time=start+j/sr;
        getrennt.push({time:ton.time,end:time,midi:ton.midi});
        ton.time=time;
        j+=Math.round(.065*sr);
      }
      getrennt.push(ton);
    }
    tabulatur(getrennt);
    return getrennt;
  }
  return Object.freeze({analyse});
})();
