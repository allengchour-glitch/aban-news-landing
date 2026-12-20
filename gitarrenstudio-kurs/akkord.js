/* Lokale Spielhilfe. Bass = stabile tiefe Tonklasse, Akkord = einfacher
 * Dreiklang für einen 4/4-Takt. Bei zu wenig Evidenz jeweils null.
 * Keine Tonartvorgabe und keine Fortschreibung des vorigen Takts. */
window.Akkord = (() => {
  'use strict';
  const namen=Object.freeze(['C','Cis','D','Es','E','F','Fis','G','As','A','B','H']);
  const N=4096, rev=new Uint16Array(N), cos=new Float32Array(N/2), sin=new Float32Array(N/2);
  for(let i=0;i<N;i++) {
    rev[i]=(rev[i>>1]>>1)|((i&1)*(N>>1));
    if(i<N/2){cos[i]=Math.cos(2*Math.PI*i/N);sin[i]=-Math.sin(2*Math.PI*i/N)}
  }

  // FFT mit bitgespiegelt eingelesenem Hann-Fenster.
  function fft(re,im) {
    for(let m=1;m<N;m*=2){
      const stride=N/(m*2);
      for(let p=0;p<N;p+=2*m){
        for(let j=0;j<m;j++){
          const i=p+j, h=i+m, k=j*stride;
          const a=cos[k]*re[h]-sin[k]*im[h], b=cos[k]*im[h]+sin[k]*re[h];
          re[h]=re[i]-a; im[h]=im[i]-b; re[i]+=a; im[i]+=b;
        }
      }
    }
  }

  function analyse(buffer,startSeconds,bpm,barCount=2) {
    const count=Number.isFinite(barCount)?Math.max(0,Math.floor(barCount)):0;
    const bars=Array.from({length:count},()=>({bass:null,chord:null}));
    const rate=buffer?.sampleRate;
    if(!Number.isFinite(rate)||rate<4000||typeof buffer.getChannelData!=='function'||
       !Number.isFinite(startSeconds)||!Number.isFinite(bpm)||bpm<=0)return bars;
    const a=buffer.getChannelData(0), b=buffer.numberOfChannels>1?buffer.getChannelData(1):null;
    const step=Math.max(1,Math.round(rate/5000)), sr=rate/step, bar=240/bpm;
    const width=Math.min(N,Math.round(Math.min(.46,bar*.24)*sr));
    if(width<sr*.18)return bars;
    const w=Float32Array.from({length:width},(_,i)=>.5-.5*Math.cos(2*Math.PI*i/width));
    const re=new Float32Array(N), im=new Float32Array(N), power=new Float32Array(N/2);
    const maxBin=Math.floor(1175*N/sr);

    const bin=Math.round(sr*.04), envelope=new Float32Array(Math.ceil(width/bin));
    function frame(pos,notes,low) {
      re.fill(0); im.fill(0); envelope.fill(0);
      let energy=0;
      for(let i=0;i<width;i++){
        let sum=0;
        for(let j=0;j<step;j++,pos++)sum+=b?(a[pos]+b[pos])*.5:a[pos];
        envelope[Math.floor(i/bin)]+=sum*sum;
        const v=sum/step*w[i]; re[rev[i]]=v; energy+=v*v;
      }
      if(!(energy>width*1e-8))return;
      // Korpusresonanzen von Kick oder Tap klingen wie tiefe Noten.
      // Mindestens vier benachbarte 40-ms-Abschnitte müssen tragfähig sein.
      const gate=Math.max(...envelope)*.105;
      let run=0;
      for(const e of envelope){run=e>gate?run+1:0;if(run>=4)break}
      if(run<4)return;
      fft(re,im);
      let highest=0;
      for(let i=0;i<=maxBin+1;i++){
        const v=re[i]*re[i]+im[i]*im[i];
        power[i]=v;highest=Math.max(highest,v);
      }
      // Breitbandiges Rauschen und kurze Anschläge allein ergeben keinen Griff.
      if(highest<.012*width*energy)return;
      const peaks=[];
      for(let i=Math.round(30*N/sr);i<maxBin;i++){
        const x=power[i-1], y=power[i], z=power[i+1];
        if(y<highest*.0025||x>=y||z>y)continue;
        const f=(i+.5*(x-z)/(x+z-2*y))*sr/N, midi=69+12*Math.log2(f/440);
        const note=Math.round(midi), distance=Math.abs(note-midi);
        if(distance>.39)continue;
        const amp=Math.sqrt(y/highest)*(1-.6*(distance/.39)**2);
        // Ein einzelner Ton bringt selbst Quinte und grosse Terz als
        // Obertöne mit. Deren Energie nicht als neue Saite zählen.
        let harmonic=false;
        for(const p of peaks) {
          const ratio=f/p.f, mult=Math.round(ratio);
          if(mult>=2&&mult<=12&&Math.abs(f-p.f*mult)<Math.max(1.7,.011*f)&&p.amp>amp*.83){
            harmonic=true;break;
          }
        }
        if(harmonic)continue;
        const pc=note%12;
        peaks.push({f,amp,pc});
      }
      if(!peaks.length)return;
      const weight=Math.sqrt(Math.sqrt(energy/width));
      const chroma=new Float32Array(12);
      let bass=null;
      for(const p of peaks){
        if(!bass&&p.f<227&&p.amp>.18)bass=p;
        chroma[p.pc]=Math.max(chroma[p.pc],Math.sqrt(p.amp));
      }
      if(bass)low[bass.pc]+=weight*Math.sqrt(bass.amp);
      for(let i=0;i<12;i++)notes[i]+=weight*chroma[i];
      return true;
    }

    for(let i=0;i<count;i++){
      const off=Math.round((startSeconds+i*bar)*rate), end=Math.min(a.length,Math.round((startSeconds+(i+1)*bar)*rate));
      if(off<0||end-off<Math.max(width*step,bar*rate*.5))continue;
      const notes=new Float64Array(12), low=new Float64Array(12);
      let valid=0;
      for(let j=0;j<8;j++){
        const pos=off+Math.floor((end-off-width*step)*j/7);
        if(frame(pos,notes,low))valid++;
      }
      const max=Math.max(...notes), sum=notes.reduce((x,y)=>x+y,0);
      if(!max||valid<2)continue;
      const bestBass=Math.max(...low), totalBass=low.reduce((x,y)=>x+y,0);
      if(bestBass>Math.max(.35*max,.56*totalBass))bars[i].bass=low.indexOf(bestBass);

      // Drei eigene Töne, deutliche Abdeckung und Abstand zum zweitbesten
      // Dreiklang. Bei zwei Akkorden im selben Takt lieber keinen anzeigen.
      let best=0,next=0,shape=null;
      for(let root=0;root<12;root++)for(const minor of [false,true]) {
        const r=notes[root], t=notes[(root+(minor?3:4))%12], q=notes[(root+7)%12];
        const score=r+t+q;
        if(score>best){
          next=best;best=score;
          shape=Math.min(r,t,q)>.24*max?{root,minor}:null;
        }else if(score>next)next=score;
      }
      if(best>.65*sum&&best-next>.16*max)bars[i].chord=shape;
    }
    return bars;
  }
  return Object.freeze({namen,analyse});
})();
