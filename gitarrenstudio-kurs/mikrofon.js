/* Lokales Mithören. step erhält die jüngsten Mono-Samples und den Zeitpunkt
 * unmittelbar dahinter, jeweils in Sekunden auf derselben Audio-Uhr. */
globalThis.SpielOhr=(()=>{
  'use strict';
  function create(rate) {
    if(!Number.isFinite(rate)||rate<8000)throw new RangeError('Ungültige Abtastrate');
    const block=Math.round(.0035*rate), dec=Math.max(1,Math.round(rate/9000));
    const sr=rate/dec, size=Math.round(sr*.048);
    const ring=new Float32Array(size), wave=new Float32Array(size);
    const min=Math.floor(sr/1080), max=Math.ceil(sr/69);
    const corr=new Float32Array(max+2);
    const bands=[{},{}];
    let cursor,n,power,high,peak,blocks,attack,last,bin,acc,head,length;
    let reference,track,updates,lastGood,locked;

    function reset() {
      cursor=null;n=power=high=peak=blocks=last=bin=acc=head=length=0;
      attack=lastGood=-Infinity; reference=track=updates=0; locked=false;
      for(const b of bands){b.mean=0;b.floor=.0003;b.tail=0}
    }
    reset();

    // Schnelle Energieänderungen im Gesamtsignal und in den Höhen.
    // Damit lässt sich ein leiser Tap über einem ausklingenden Kick finden.
    function rising(b,x) {
      if(!blocks){b.mean=x;b.floor=Math.max(.0003,Math.min(x,.012))}
      const hit=x>Math.max(.0015,1.93*b.mean,2.16*b.floor,.48*b.tail);
      b.mean+=.14*(x-b.mean);
      b.floor+=(x<b.floor ? .1 : .004)*(Math.min(x,3*b.floor)-b.floor);
      b.tail=Math.max(x,.921*b.tail);
      return hit;
    }

    // Normalisierte Autokorrelation. Ein frühes, ausreichend starkes
    // Maximum verhindert, dass auch Vielfache der Periode als Ton gelten.
    function frequency(){
      if(length<size)return 0;
      let mean=0;
      for(let i=0;i<size;i++)mean+=ring[i];
      mean/=size;
      let energy=0,early=0;
      for(let i=0;i<size;i++){
        const x=ring[(head+i)%size]-mean;
        wave[i]=x; energy+=x*x;
        if(i<(size>>1))early+=x*x;
      }
      if(energy<size*1.44e-6||(!locked&&energy-early<early*.655))return 0;
      let denom=2*energy, best=0;
      for(let lag=1;lag<=max+1;lag++){
        let r=0;
        for(let j=lag;j<size;j++)r+=wave[j]*wave[j-lag];
        denom-=wave[lag-1]**2+wave[size-lag]**2;
        const y=2*r/(denom+1e-14);
        corr[lag]=y;
        if(lag>=min&&lag<=max&&y>best)best=y;
      }
      if(best<.81)return 0;
      const bound=best*.934;
      for(let lag=min;lag<=max;lag++){
        const a=corr[lag-1],b=corr[lag],c=corr[lag+1];
        if(b<bound||b<=a||b<c)continue;
        const hz=sr/(lag+.5*(a-c)/(a-2*b+c));
        return hz>=69&&hz<=1080?hz:0;
      }
      return 0;
    }

    function note(time,level) {
      // Kurze, schnell abfallende Korpusresonanzen nicht als Note melden.
      if(time-attack<.065||level<.0012||(!locked&&level<reference*.315))return null;
      const hz=frequency();
      if(!hz){updates=0;return null}
      const m=69+12*Math.log2(hz/440);
      if(time-lastGood>.065||Math.abs(track-m)>.46||!updates){
        track=m;updates=1;
      }else{
        track+=.44*(m-track);
        updates++;
      }
      lastGood=time;
      if(updates<2)return null;
      locked=true;
      const midi=Math.round(track);
      return {hz:440*2**((track-69)/12),midi,cents:100*(track-midi)};
    }

    function step(frame,time){
      if(!frame?.length||!Number.isFinite(time))return {onset:null,pitch:null,level:0};
      // Überlappungen nur einmal in die laufenden Filter füttern.
      const end=Math.round(time*rate), start=end-frame.length;
      if(cursor!==null&&(end<cursor||start-cursor>.004*rate))reset();
      const begin=cursor===null?0:Math.max(0,cursor-start);
      let level=0,onset=null;
      for(let j=0;j<frame.length;j++)level+=frame[j]*frame[j];
      level=Math.sqrt(level/frame.length);
      if(begin>0)last=frame[begin-1];
      else if(cursor!==null&&start>cursor){
        // 2048 Werte reichen bei 96 kHz nur für rund 21 ms. Kleine Lücken
        // nicht aus der Tonhöhenachse schneiden oder als Anschlag zählen.
        last=frame[0];
        bin+=start-cursor;
        while(bin>=dec){
          ring[head]=0;head=(head+1)%size;
          if(length<size)length++;
          bin-=dec;acc=0;
        }
      }
      for(let i=begin;i<frame.length;i++){
        const x=frame[i],d=x-last;
        last=x;power+=x*x;high+=d*d;peak=Math.max(peak,Math.abs(x));
        acc+=x;
        if(++bin===dec){
          ring[head]=acc/dec;head=(head+1)%size;
          if(length<size)length++;
          bin=0;acc=0;
        }
        if(++n!==block)continue;
        const value=Math.sqrt(power/n), at=(start+i+1-n)/rate;
        const lowHit=rising(bands[0],.8*value+.2*peak);
        const highHit=rising(bands[1],Math.sqrt(high/n)*1.6);
        if(blocks>1&&at-attack>.078&&(lowHit||highHit)){
          onset=attack=at;
          locked=false;updates=0;reference=0;
        }
        if(at-attack<.045)reference=Math.max(reference,value);
        n=power=high=peak=0;blocks++;
      }
      cursor=end;
      return {onset,pitch:note(time,level),level};
    }
    return {step,reset};
  }
  return Object.freeze({create});
})();

class GitarrenOhr extends AudioWorkletProcessor{
  constructor(){
    super();
    this.detector=globalThis.SpielOhr.create(sampleRate);
    this.frame=new Float32Array(512);
    this.count=0;
  }
  process(inputs){
    const x=inputs[0]?.[0];if(!x)return true;
    for(let i=0;i<x.length;i++){
      this.frame[this.count++]=x[i];
      if(this.count===this.frame.length){
        const time=(currentFrame+i+1)/sampleRate;
        const result=this.detector.step(this.frame,time);
        this.port.postMessage({time,result});this.count=0;
      }
    }
    return true;
  }
}
registerProcessor('gitarren-ohr',GitarrenOhr);
