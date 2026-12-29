// Feste Puffer für alle Welten. Auch bei zwölf Spielern bleibt die Zahl der Zeichenaufrufe klein.
export function effekte(sz) {
  const T = THREE, objekt = new T.Object3D(), farbe = new T.Color();
  const ruhig = matchMedia("(prefers-reduced-motion: reduce)");
  function feld(form, anzahl) {
    const m = new T.InstancedMesh(form, new T.MeshBasicMaterial(), anzahl);
    m.instanceMatrix.setUsage(T.DynamicDrawUsage);
    // Diese Three-Version legt den Farbpuffer beim ersten Aufruf in Größe von count an.
    m.setColorAt(0, farbe);
    m.instanceColor.setUsage(T.DynamicDrawUsage);
    m.frustumCulled = false;
    sz.add(m);
    return m;
  }
  const licht = feld(new T.OctahedronGeometry(1), 230);
  const spuren = feld(new T.SphereGeometry(1, 6, 4), 192);
  const reifen = feld(new T.TorusGeometry(1, 0.038, 5, 40), 24);
  function setze(m, x, y, z, a, b, c, rx, ry, rz, f) {
    if (m.count >= m.instanceMatrix.count) return;
    objekt.position.set(x, y, z);
    objekt.scale.set(a, b, c);
    objekt.rotation.set(rx, ry, rz);
    objekt.updateMatrix();
    m.setColorAt(m.count, farbe.set(f));
    m.setMatrixAt(m.count++, objekt.matrix);
  }
  const klima = [
    [0x93fffb,0xffffff], [0xffb9ec,0xffe074], [0xb2e6ff,0xffffff], [0xa2f577,0xffe465],
    [0xb3afff,0xffc066], [0x9eefff,0xfffdca], [0xffaf62,0xff799c], [0xdbffff,0xffffff],
    [0xff8b49,0xffd090], [0xffe350,0xfffaf0], [0xff69bc,0x92ffed], [0xb6ff82,0xe0a1ff],
    [0xffe084,0xffffff],
  ];
  const zuletzt = new Map(), weg = [];
  let runde, schritt = 0;
  return (s, ich, folgt, t, menue) => {
    licht.count = spuren.count = reifen.count = 0;
    const jagd = s.phase === "jagd";
    if (!jagd || runde !== s.nr) { weg.length = 0; zuletzt.clear(); runde = s.nr; }
    if (jagd && ich.id === s.sucher) {
      for (const p of [...s.spieler, ...s.kopien]) {
        if (p.og!==ich.og || p === ich || p.aus || !p.dabei || p.schutz) { zuletzt.delete(p.id); continue; }
        const alt = zuletzt.get(p.id);
        const d = alt ? Math.hypot(p.x-alt.x,p.z-alt.z) : Infinity;
        if (d < 0.52) continue;
        zuletzt.set(p.id,{x:p.x,z:p.z});
        if (d > 2) continue;
        const seite = ++schritt % 2 ? 0.09 : -0.09;
        weg.push({og:p.og,x:p.x+Math.cos(p.w)*seite,z:p.z-Math.sin(p.w)*seite,w:p.w,t});
      }
      while (weg.length && (t-weg[0].t > 3.5 || weg.length > 192)) weg.shift();
      if (ich.spur) for (const f of weg) {
        if(f.og!==ich.og)continue;
        const k = Math.min(1,(3.5-t+f.t)*1.3,ich.spur*3);
        setze(spuren,f.x,0.065,f.z,0.085*k,0.036,0.154*k,0,f.w,0,t-f.t<1 ? 0xff355a : 0xff9d26);
      }
    }
    if (jagd && !ich.aus) {
      const k = ich.scan || ich.spur || ich.schutz;
      if (k) {
        const c = ich.scan ? 0x39faff : ich.spur ? 0xff722e : 0x96f6ff;
        setze(reifen,ich.x,0.09,ich.z,0.69,0.69,1,Math.PI/2,0,0,c);
        if (!ruhig.matches) for (let i=0;i<12;i++) {
          const a=t*3+i*2.4;
          setze(licht,ich.x+Math.sin(a)*0.65,0.2+(i/12)*1.4,ich.z+Math.cos(a)*0.65,
            0.04,0.085,0.04,0,a,0,c);
        }
      }
    }
    if (!ruhig.matches) {
      // Blüten, Eiskristalle und aufsteigende Funken folgen dem Ausschnitt der Kamera.
      const n=s.welt, palette=klima[n], sturm=s.einsatz>0, steigt=[4,6,8,11].includes(n);
      for (let i=0;i<(sturm ? 88 : menue ? 30 : 42);i++) {
        const u=(i*0.618+t*(sturm ? 0.31 : 0.13))%1;
        const x=folgt.x+((i*7.61+t*(sturm?1.9:0.32))%13)-6.5+Math.sin(t+i)*0.32;
        const z=folgt.z+((i*3.73)%11)-5.5;
        const k=(sturm?0.064:0.041)*Math.sin(u*Math.PI);
        setze(licht,x,0.1+4.6*(steigt?u:1-u),z,k,n===7?k:k*1.75,k*0.6,i+t,i,t*1.4,palette[i%2]);
      }
      if (folgt.boost && jagd) for (let i=0;i<18;i++) {
        const d=(t*4+i*0.618)%1, w=folgt.w, r=(i%2?1:-1)*0.36;
        setze(licht,folgt.x-Math.sin(w)*d+Math.cos(w)*r,0.11+(i%5)*0.12,
          folgt.z-Math.cos(w)*d-Math.sin(w)*r,0.034,0.027,(1-d)*0.45,0,w,0,i%3?0xffea77:0xffffff);
      }
      if (s.phase !== "ende") for (const e of s.effekte) {
        if((e.og||0)!==(folgt.og||0))continue;
        if (["sahne","platsch","rutsch","reingelegt"].includes(e.a)) {
          const u=Math.min(1,e.t);
          for(let i=0;i<27;i++) {
            const a=i*2.4, r=(1-u)*(.8+(i%7)*.27);
            const k=u*(.08+(i%4)*.035);
            const f=e.a==="rutsch"||e.a==="reingelegt" ? 0xffcd00 : i%8 ? 0xffffff : 0xff3463;
            setze(licht,e.x+Math.sin(a)*r,.2+u*(.5+(1-u)*(i%6+3)),e.z+Math.cos(a)*r,k,k,k*.83,t*3,a,0,f);
          }
        }
        if (e.id!==ich.id || !["tausch","portal","serie","geist","gefangen","wechsel","spur"].includes(e.a)) continue;
        const u=Math.min(1,e.t), c=e.a==="serie"?0xffcf32:e.a==="gefangen"?0xff3654:0x66ffef;
        for(let i=0;i<3;i++) {
          const r=(0.5+i*0.17)*(1.7-u);
          setze(reifen,e.x,0.12+(1-u)*(i+1)*0.6,e.z,r,r,u,Math.PI/2,0,0,c);
        }
        for (let i=0;i<23;i++) {
          const a=i*2.4+t*4, r=0.4+(1-u)*(1+i%3)*0.45;
          setze(licht,e.x+Math.sin(a)*r,0.15+(1-u)*(1+i%4),e.z+Math.cos(a)*r,
            u*0.07,u*0.18,u*0.07,0,a,1,c);
        }
      }
    }
    for (const m of [licht,spuren,reifen]) {
      m.visible = m.count>0;
      if (m.visible) {
        m.instanceColor.needsUpdate = true;
        m.instanceMatrix.needsUpdate = true;
      }
    }
  };
}
