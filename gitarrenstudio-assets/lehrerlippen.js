/* Vier Lippenkanäle bei 50 Hz. Die Audiozeit bleibt auch nach Sprüngen massgebend. */
(function () {
  'use strict';
  const hz = 50, stride = 10; // Mund, Betonung, Unterlippe, Zunge, Lidschlag, Blick und Brauen
  const neutral = () => ({ jaw:0, wide:0, round:0, closed:0 });
  let last = null, lastVoice, track = null;

  function prepare(curve,voice) {
    let bytes;
    try { bytes = atob(curve); } catch (_) { return null; }
    const count = bytes.length / 4;
    if (!Number.isInteger(count) || count < 2) return null;

    // Nur der aktive Clip bleibt im Speicher. Zwei stumme Randwerte pro Seite.
    const src = new Float32Array((count+4)*4);
    for (let i=0; i<bytes.length; i++) src[8+i] = bytes.charCodeAt(i)/255;
    const out = new Float32Array(count*stride);
    const active=i=>src[i]||src[i+1]||src[i+2]||src[i+3];
    // Die deutsche Spur enthält zwischen Wörtern oft nur 40–100 ms Stille.
    // Den Kiefer dort nicht zuklappen und den folgenden Vokal vorbereiten.
    // B, P und M bleiben echte Verschlüsse.
    let lastBlink=-55, beats=0;
    for(let i=0;i<count;){
      if(active(8+4*i)){i++;continue}
      const from=i;
      while(i<count&&!active(8+4*i))i++;
      if(!from||i===count)continue;
      const gap=i-from;
      if(gap<=6){
        const left=4*from+4,right=4*i+8;
        for(let k=from;k<i;k++){
          const t=(k-from+1)/(gap+1);
          for(let c=0;c<3;c++){
            const a=src[left+c]*Math.exp(-3.4*t*t);
            const b=src[right+c]*Math.exp(-(c===2?2.3:3.4)*(1-t)**2);
            src[k*4+8+c]=Math.max(a,b)*.74;
          }
        }
      }else if(gap>=10&&from>=25&&i<count-9){
        // Lidschluss nach dem letzten Laut. Der Blick kehrt etwas vor
        // der nächsten Silbe zurück. Keine periodische Schleife je Satz.
        const center=from+Math.min(6,Math.floor(gap*.35));
        const blink=center-lastBlink>=112;
        if(blink)lastBlink=center;
        const side=beats++%2?-1:1;
        for(let k=from-5;k<=Math.min(count-1,i+12);k++){
          const j=k*stride,d=k-center;
          if(blink)out[j+7]=Math.min(1,1.2*Math.exp(-(d*d)/(d>0?18:5)));
          out[j+8]=side*Math.max(0,Math.min(1,(k-from+2)/4,(i-k)/5));
          out[j+9]=Math.exp(-((k-i+1)**2)/47);
        }
      }
    }
    function mix(i, prev2, prev, now, next, next2) {
      return prev2*src[i-8] + prev*src[i-4] + now*src[i] + next*src[i+4] + next2*src[i+8];
    }
    for (let i=0; i<count; i++) {
      const a = (i+2)*4, j = i*stride;
      // Der Kiefer folgt etwas träger. Die Lippen bilden die nächste Rundung früher.
      const jaw   = mix(a,   .09, .26, .42, .19, .04);
      const wide  = mix(a+1, .05, .19, .43, .24, .09);
      const round = mix(a+2, .03, .14, .37, .31, .15);

      // Kurze Worteinschnitte überbrücken, längere Atempausen neutral lassen.
      if (!(src[a] || src[a+1] || src[a+2] || src[a+3])) {
        const before = src[a-4] + src[a-3] + src[a-2] + src[a-1];
        const after = src[a+4] + src[a+5] + src[a+6] + src[a+7];
        if (!before || !after) continue;
      }
      // Der Verschluss von B, P und M hat Vorrang vor den benachbarten Vokalen.
      const close = Math.max(src[a+3], .40*src[a-1], .43*src[a+7]);
      const open = Math.max(0, 1-close*close*1.1);
      out[j] = jaw*open;
      out[j+1] = wide*(1-.55*round)*open;
      out[j+2] = round*(1-.45*wide)*open;
      out[j+3] = close;
    }

    // Brauen und Kopf folgen ganzen Silben, nicht jedem Wechsel der Mundform.
    const stress = new Float32Array(count+16);
    for (let i=0; i<count; i++) {
      const j = i*stride;
      stress[i+7] = .95*out[j] + .25*out[j+1] + .16*out[j+2];
    }
    for (let i=0; i<count; i++) {
      let sum = 0;
      for (let k=0; k<17; k++) sum += (9-Math.abs(k-8))*stress[i+k];
      // Beim Start und Ende der Ansage darf der Kopf nicht springen.
      out[i*stride+4] = Math.min(1, 1.45*sum/81, .09*i, .09*(count-1-i));
    }
    // Nur die mitgelieferte Aufnahme hat diese zusätzlichen Lautzeiten.
    // Bei einem eigenen Sprachpaket kann derselbe Satz anders betont sein.
    const original=window.Danielkurs?.[voice]||window.Reisestimme?.[voice]||window.Daniel?.[voice]||window.Meisterstimme?.[voice]||window.Livestimme?.[voice];
    const marks=original?.lip===curve && window.Artikulation?.[voice];
    if(marks){
      for(let k=0;k<marks.length;k+=2){
        const a=marks[k],duration=marks[k+1],b=a+Math.abs(duration)-1;
        const ch=duration>0?5:6;
        for(let i=Math.max(1,a-2);i<=Math.min(count-2,b+2);i++){
          const j=i*stride;
          if(!out[j]&&!out[j+1]&&!out[j+2])continue;
          const weight=[1,.62,.16][Math.max(0,a-i,i-b)]*(1-out[j+3]);
          out[j+ch]=Math.max(out[j+ch],weight);
        }
      }
    }
    return {samples:out, hasBlink:lastBlink>=0};
  }

  // Monotone Hermite-Interpolation. Sie hält die Spitzen und schwingt nicht über.
  function slope(a,b) {
    return a*b > 0 ? 2*a*b/(a+b) : 0;
  }
  function pose(curve,seconds,voice) {
    if (typeof curve !== 'string' || !curve || !Number.isFinite(seconds) || seconds < 0)
      return neutral();
    if (curve !== last || voice!==lastVoice) {
      track = prepare(curve,voice);
      last = curve;lastVoice=voice;
    }
    const p = seconds*hz, frame = Math.floor(p), start = frame*stride;
    if (!track || start+stride >= track.samples.length) return neutral();
    const values=track.samples;
    const t = p-frame, inv = 1-t;
    function sample(channel) {
      const i = start+channel, a = values[i], b = values[i+stride], d = b-a;
      if (!d || !t) return a;
      const left = i>=stride ? slope(a-values[i-stride],d) : 0;
      const right = i+2*stride<values.length ? slope(d,values[i+2*stride]-b) : 0;
      return a + d*t*t*(3-2*t) + t*inv*(inv*left-t*right);
    }
    return {jaw:sample(0),wide:sample(1),round:sample(2),closed:sample(3),
      accent:sample(4),fv:sample(5),tongue:sample(6),
      speechBlink:track.hasBlink?sample(7):null,speechLook:sample(8),speechLift:sample(9)};
  }
  window.Lehrerlippen = Object.freeze({pose});
})();
