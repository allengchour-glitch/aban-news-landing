// Einmal gezeichnete Reaktorplatte, gemeinsame Schatten und Leuchtspuren.
window.SurvivorSturm = function (T, scene) {
  const tau = Math.PI * 2;
  function texture(size, paint) {
    const canvas = document.createElement('canvas');
    canvas.width = canvas.height = size;
    const ctx = canvas.getContext('2d');
    ctx.translate(size/2, size/2);
    paint(ctx);
    return new T.CanvasTexture(canvas);
  }
  const deck = texture(1536, c => {
    function arc(r, a, b, w, color) {
      c.beginPath();
      c.arc(0, 0, r, a, b);
      c.strokeStyle = color;
      c.lineWidth = w;
      c.stroke();
    }
    const steel = c.createRadialGradient(0,0,60,0,0,753);
    ['#275377','#10253f','#1b314a','#0b162a','#253450','#111a2e'].forEach((v,i)=>steel.addColorStop(i/5,v));
    arc(388,0,tau,730,steel);
    for (let i=0;i<24;i++) {
      c.rotate(tau/24);
      for (const r of [146,258,390,550,695]) {
        const d = r===390 ? 148 : 102;
        arc(r,0,.257,d,'#020816');
        arc(r,.003,.257,d-3,'#526985');
        arc(r,.004,.256,d-6,steel);
        arc(r-d/2+9,.025,.23,2,'#415270');
        for (const x of [r-d/2+15,r+d/2-15]) {
          c.fillStyle='#020917';
          c.fillRect(x,8,6,6);
        }
      }
      c.save();
      c.rotate(.13);
      const light = i%3 ? '#52deff' : '#ffae47';
      for (const r of [205,462,622]) {
        arc(r,-.103,.103,9,'#040c1a');
        arc(r,-.08,.08,3,light);
      }
      if (i%3===0) {
        c.fillStyle='#7ba1c6';
        c.font='bold 29px monospace';
        c.fillText('0'+(i/3+1),515,10);
        c.fillStyle='#ffc168';
        c.transform(1,0,-.5,1,0,0);
        for(let j=-3;j<=3;j++) c.fillRect(654,j*16,40,8);
      } else {
        c.fillStyle='#060e21';
        for(let j=-5;j<=5;j++) c.fillRect(524,j*8,34,5);
      }
      c.restore();
    }
    for(let i=0;i<120;i++) {
      c.rotate(tau/120);
      c.fillStyle=i%5?'#5497b9':'#9bffff';
      c.fillRect(282,0,i%5?8:20,3);
    }
  });
  const plate = new T.Mesh(new T.PlaneGeometry(36,36),new T.MeshBasicMaterial({map:deck,alphaTest:.5}));
  plate.rotation.x=-Math.PI/2;
  plate.position.y=.038;
  scene.add(plate);

  const shade=texture(64,c=>{
    const g=c.createRadialGradient(0,0,0,0,0,32);
    g.addColorStop(0,'#000312fa');
    g.addColorStop(.52,'#000312aa');
    g.addColorStop(1,'#00031200');
    c.fillStyle=g;
    c.fillRect(-32,-32,64,64);
  });
  const shadows=new T.InstancedMesh(new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({
    map:shade,transparent:true,depthWrite:false
  }),204);
  shadows.frustumCulled=false;
  scene.add(shadows);
  const stamp=new T.Object3D();
  stamp.rotation.x=-Math.PI/2;
  function shadow(p,s) {
    if(shadows.count>=204)return;
    stamp.position.set(p.x,.085,p.z+.16);
    stamp.scale.set(2.75*s,2.2*s,1);
    stamp.updateMatrix();
    shadows.setMatrixAt(shadows.count++,stamp.matrix);
  }

  const geo=new T.BufferGeometry();
  const coords=new Float32Array(96*18), colors=new Float32Array(coords.length);
  geo.setAttribute('position',new T.BufferAttribute(coords,3));
  geo.setAttribute('color',new T.BufferAttribute(colors,3));
  const trails=new T.Mesh(geo,new T.MeshBasicMaterial({
    vertexColors:true,transparent:true,depthWrite:false,side:T.DoubleSide,blending:T.AdditiveBlending
  }));
  trails.frustumCulled=false;
  scene.add(trails);
  let n;
  function tracer(x,z,vx,vz,hot) {
    if(n>=coords.length)return;
    const len=Math.hypot(vx,vz)||1;
    const dx=vx/len,dz=vz/len;
    for(const w of [.32,.11]){
      const tip=w===.11?.23:0;
      coords.set([x+dz*w+dx*tip,.9,z-dx*w+dz*tip,x-dz*w+dx*tip,.9,z+dx*w+dz*tip,x-dx*3,.9,z-dz*3],n);
      const r=hot?1:.08,g=hot?.38:.88,b=hot?.04:1;
      colors.set(w===.11?[1,1,1,1,1,1,r,g,b]:[r,g,b,r,g,b,0,0,0],n);
      n+=9;
    }
  }
  return function(player,partner,enemies,bullets,remote,hot){
    shadows.count=0;
    shadow(player.position,1.25);
    if(partner)shadow(partner.position,1.25);
    for(const e of enemies)if(e.active)shadow(e.m.position,e.m.scale.x);
    shadows.instanceMatrix.needsUpdate=true;
    n=0;
    if(remote){
      for(const a of remote)tracer(a[0],a[1],a[2],a[3],hot);
    }else{
      for(const b of bullets)if(b.active)tracer(b.m.position.x,b.m.position.z,b.vx,b.vz,hot);
    }
    geo.setDrawRange(0,n/3);
    geo.attributes.position.needsUpdate=geo.attributes.color.needsUpdate=true;
  };
};
