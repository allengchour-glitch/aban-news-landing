/* Schätzt aus einem lokalen AudioBuffer das Tempo und eine betonte Eins
 * für zwei 4/4-Takte. Synchrone Rückgabe {bpm, offset in Sekunden} oder null.
 * Die Wellenform wird nur gelesen, keine Wiedergabe oder Speicherung. */
window.DrummingBeat = function DrummingBeat(buffer) {
  'use strict';
  if (!buffer || typeof buffer.getChannelData !== 'function') return null;
  const rate=buffer.sampleRate, duration=buffer.length/rate || buffer.duration;
  if (!(rate>0 && duration>=480/140 && Number.isFinite(duration))) return null;
  const hz=200, n=Math.floor(Math.min(duration,52)*hz);
  const power=new Float32Array(n), low=new Float32Array(n), high=new Float32Array(n);
  const alpha=1-Math.exp(-2*Math.PI*170/rate);
  // Kanäle separat auswerten. Gegenphasige Stereoanteile bleiben erhalten.
  for(let ch=0;ch<Math.min(buffer.numberOfChannels||1,2);ch++) {
    const y=buffer.getChannelData(ch);
    let lp=0, previous=0;
    for(let i=0;i<n;i++) {
      const first=Math.floor(i*rate/hz), end=Math.floor((i+1)*rate/hz);
      let sum=0, bass=0, edge=0, peak=0;
      for(let j=first;j<end;j++) {
        const x=y[j], dx=x-previous;
        previous=x; lp+=alpha*(x-lp);
        sum+=x*x; bass+=lp*lp; edge+=dx*dx;
        peak=Math.max(peak,Math.abs(x));
      }
      const m=1/(end-first);
      power[i]=Math.max(power[i],.82*Math.sqrt(sum*m)+.18*peak);
      low[i]=Math.max(low[i],Math.sqrt(bass*m));
      high[i]=Math.max(high[i],Math.sqrt(edge*m));
    }
  }
  // Positive Energieänderungen in drei Bändern. Ein ausklingender Ton
  // oder eine gleichmässige Fläche soll keine neue Taktschätzung auslösen.
  const flux=new Float32Array(n);
  let peak=0;
  for(const band of [power,low,high]) {
    let top=0;
    for(const v of band)top=Math.max(top,v);
    if(!(top>1e-5))continue;
    const scale=(band===low?.8:band===high?.65:1)/top;
    let sum=0;
    for(let i=0;i<n;i++) {
      const rise=band[i]-.27*sum;
      if(rise>0)flux[i]+=scale*rise;
      sum+=band[i]-(band[i-4]||0);
      peak=Math.max(peak,flux[i]);
    }
  }
  if(!peak)return null;
  const hits=[];
  let attacks=0;
  for(let i=0;i<n;i++) {
    const v=flux[i];
    if(v<.045*peak)continue;
    let max=true;
    for(let j=Math.max(0,i-10);j<=Math.min(n-1,i+10);j++){
      if(flux[j]>v || (j<i&&flux[j]===v)){max=false;break;}
    }
    if(!max)continue;
    let start=i, energy=0, bass=0;
    while(start>0 && i-start<4 && power[start-1]>.16*power[i] && power[start-1]<power[start]*1.2)start--;
    for(let j=start;j<Math.min(n,start+15);j++) {
      energy+=power[j]*power[j];bass+=low[j]*low[j];
    }
    const prior=((power[start-1]||0)+(power[start-2]||0)+(power[start-3]||0)+(power[start-4]||0))/4;
    if(power[i]>1.34*prior)attacks++;
    hits.push({t:start,weight:Math.sqrt(v/peak),body:Math.sqrt(energy)+1.4*Math.sqrt(bass)});
  }
  if(hits.length<4 || attacks<3)return null;

  // Zeitabstandshistogramm statt FFT. Das Tempo muss mehrere Abstände
  // zugleich erklären, insbesondere Viertel und ganze Takte.
  const hist=new Float64Array(Math.ceil(8*60/45*hz)+32);
  let mass=0, bodyMax=0;
  for(const h of hits)bodyMax=Math.max(bodyMax,h.body);
  if(!bodyMax)return null;
  for(const h of hits)h.weight=.16*h.weight+.84*h.body/bodyMax;
  for(let i=0;i<hits.length;i++){
    const a=hits[i];mass+=a.weight*a.weight;
    for(let j=i+1;j<hits.length;j++){
      const gap=hits[j].t-a.t;
      if(gap>=hist.length)break;
      hist[gap]+=a.weight*hits[j].weight;
    }
  }
  function corr(t,span){
    let s=0;
    for(let j=Math.ceil(t-span);j<=t+span;j++){
      const x=(j-t)/span;
      s+=hist[j]*(1-x*x)**3;
    }
    return s;
  }
  let bpm=0, best=0;
  for(let b=45;b<=140;b++){
    if(480/b>duration+.001)continue;
    const p=60*hz/b;
    const score=.35*corr(p,10)+.19*corr(2*p,11)+.1*corr(3*p,12)
      +.23*corr(4*p,14)+.13*corr(8*p,18)-.074*corr(.5*p,8);
    const weighted=score*(1-.000019*(b-98)**2)*(b<60?.94:1);
    if(weighted>best){best=weighted;bpm=b;}
  }
  if(!bpm || best<.165*mass)return null;

  const period=60*hz/bpm, latest=Math.max(0,duration-480/bpm);
  const pulse=new Float32Array(n+1), accent=new Float32Array(n+1);
  for(const h of hits){
    const a=h.body/bodyMax;
    for(let j=Math.max(0,h.t-14);j<=Math.min(n,h.t+14);j++){
      const fit=(1-((j-h.t)/15)**2)**2;
      pulse[j]=Math.max(pulse[j],fit*h.weight);
      accent[j]=Math.max(accent[j],fit*a);
    }
  }
  // Die erste substanzielle Eins und ihre Wiederholung vier Schläge
  // später bevorzugen. Ein kurzer Einzählklick besitzt wenig Bassenergie.
  let offset=0, quality=0;
  for(const h of hits){
    const t=h.t;
    if(t/hz>latest+.02)break;
    let s=0, count=0;
    for(let k=0;k<8;k++){
      const j=Math.round(t+k*period);
      if(j>=n)break;
      s+=.45*pulse[j]+accent[j]*(k===0?1.65:k===4?1.28:.32);
      if(pulse[j]>.14)count++;
    }
    if(count<3)continue;
    s*=1-.0032*t/hz-(t>30*hz?.12:0);
    if(s>quality){quality=s;offset=Math.min(t/hz,latest);}
  }
  return quality>0?{bpm,offset}:null;
};
