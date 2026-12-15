(function(global){
 'use strict';
 // Eigene Chibi-Geometrie, Fassung 2: Haare aus Strähnen, grosse Augen, Kleidungsdetails.
 // Keine Assets/Texturen und keine Zufallswerte: gleiche Eingabe ergibt gleiche Geometrie (Koop).
 // Vier Materialien (Haut, Stoff, Glanz, Haar); alle Farben liegen als Vertexfarben vor.
 global.LPCharacterArt=function(T,color,cfg,palette,coarse){
  cfg=cfg||{g:'m',style:0,skin:0};
  var female=cfg.g==='f',style=cfg.style|0,hs=cfg.hstyle|0,top=cfg.top|0,PI=Math.PI;
  var bodyHex=cfg.cloth>=0?palette.clothes[cfg.cloth%palette.clothes.length]:color;
  var skinHex=palette.skin[(cfg.skin|0)%palette.skin.length],pantsHex=palette.pants[(cfg.pants|0)%palette.pants.length];
  var hairHex=cfg.hair>=0?palette.hair[cfg.hair%palette.hair.length]:palette.hair[(style*2+(cfg.skin|0)+(female?0:1))%palette.hair.length];
  var irisHex=palette.eyes[(style+(cfg.skin|0)+(female?0:1))%palette.eyes.length];
  var n=coarse?16:24,small=coarse?10:14,tiny=coarse?6:8,micro=coarse?5:6;

  // ---------- Farben und Materialien ----------
  function lin(hex){return new T.Color(hex).convertSRGBToLinear();}
  function mul(c,k){return c.clone().multiplyScalar(k);}
  function mix(a,b,t){return a.clone().lerp(b,t);}
  function grey(f){return new T.Color(f,f,f);}
  function mat(rough,env){return new T.MeshStandardMaterial({color:0xffffff,roughness:rough,metalness:0,envMapIntensity:env||.18,vertexColors:true});}
  var M={skin:mat(.92),cloth:mat(.86),gloss:mat(.3,.45),hair:mat(.68,.3)};
  M.hair.color.copy(lin(hairHex));
  var C={skin:lin(skinHex),cloth:lin(bodyHex),pants:lin(pantsHex),white:lin(0xf6f1e7),dark:lin(0x24232e),gold:lin(0xe0b04e),
   lip:lin(0xa4514a),iris:lin(irisHex),rosy:lin(0xd97875),one:new T.Color(1,1,1)};
  C.rosy=mix(new T.Color(Math.min(1,C.skin.r*1.25),C.skin.g*.7,C.skin.b*.72),C.rosy,.4);C.trim=mul(C.cloth,.5);C.skinDark=mul(C.skin,.66);C.blush=mix(C.skin,C.rosy,.42);C.pantsDark=mul(C.pants,.62);C.sole=lin(0xfaf6ee);
  var tmp=new T.Color();
  function sm(t){t=t<0?0:t>1?1:t;return t*t*(3-2*t);}
  function sq(v){return v*v;}
  function lerp(a,b,t){return a+(b-a)*t;}
  function V(x,y,z){return new T.Vector3(x,y,z);}

  // ---------- Gerüst ----------
  var root=new T.Group();root.name='lp-chibi';var head=new T.Group();head.name='head';head.position.y=1.04;
  var rig=[];
  function group(parent,name,x,y,z){var g=new T.Group();g.name=name;g.position.set(x||0,y||0,z||0);parent.add(g);rig.push(g);return g;}
  // Farbe: T.Color oder Funktion(x,y,z,tmp) in Geometrie-Koordinaten (vor Skalierung/Drehung).
  function ink(geo,col){var a=geo.attributes.position,c=new Float32Array(a.count*3),f=typeof col==='function';
   for(var i=0;i<a.count;i++){var k=f?col(a.getX(i),a.getY(i),a.getZ(i),tmp):col;c[i*3]=k.r;c[i*3+1]=k.g;c[i*3+2]=k.b;}
   geo.setAttribute('color',new T.BufferAttribute(c,3));return geo;}
  function add(parent,geo,m,col,x,y,z,sx,sy,sz,rx,ry,rz){
   if(col)ink(geo,col);else if(!geo.attributes.color)ink(geo,C.one);
   var o=new T.Mesh(geo,m);o.position.set(x||0,y||0,z||0);o.scale.set(sx===undefined?1:sx,sy===undefined?1:sy,sz===undefined?1:sz);o.rotation.set(rx||0,ry||0,rz||0);
   o.castShadow=true;o.receiveShadow=true;parent.add(o);return o;}
  function oval(parent,m,col,x,y,z,rx,ry,rz,ax,ay,az,seg){seg=seg||small;return add(parent,new T.SphereGeometry(1,seg,Math.max(4,Math.round(seg*.75))),m,col,x,y,z,rx,ry,rz,ax,ay,az);}
  function tube(parent,points,r,m,col,segments){return add(parent,new T.TubeGeometry(new T.CatmullRomCurve3(points.map(function(p){return V(p[0],p[1],p[2]);})),segments||12,r,coarse?5:7,false),m,col);}
  function profile(rows,y){var k=0;while(k<rows.length-2&&y>=rows[k+1][0])k++;var a=rows[k],b=rows[k+1],t=Math.max(0,Math.min(1,(y-a[0])/(b[0]-a[0]||1)));return [y,lerp(a[1],b[1],t),lerp(a[2],b[2],t),lerp(a[3]||0,b[3]||0,t)];}
  function withRows(rows,ys){var all=rows.slice();ys.forEach(function(y){if(y>rows[0][0]&&y<rows[rows.length-1][0])all.push(profile(rows,y));});all.sort(function(a,b){return a[0]-b[0];});return all;}
  // Elliptische Querschnitte: geschlossene, kontinuierliche Körper-/Kleidungsformen.
  function loft(rows,segments,deform){var p=[],indices=[],uv=[];segments=segments||n;
   for(var i=0;i<rows.length;i++)for(var j=0;j<=segments;j++){var a=j/segments*PI*2,row=rows[i],x=Math.sin(a)*row[1],y=row[0],z=Math.cos(a)*row[2]+(row[3]||0);
    var v=deform?deform(x,y,z,a,i):[x,y,z];p.push(v[0],v[1],v[2]);uv.push(j/segments,i/(rows.length-1));
    if(i<rows.length-1&&j<segments){var q=i*(segments+1)+j,b=q+segments+1;indices.push(q,q+1,b,q+1,b+1,b);}}
   var g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(indices);g.computeVertexNormals();smoothSeam(g,segments,rows.length);return g;}
  // Die Naht liegt bei a=0: beide Randnormalen müssen identisch sein.
  function smoothSeam(g,segments,rows){var a=g.attributes.normal;for(var i=0;i<rows;i++){var l=i*(segments+1),r=l+segments,v=V(a.getX(l)+a.getX(r),a.getY(l)+a.getY(r),a.getZ(l)+a.getZ(r)).normalize();a.setXYZ(l,v.x,v.y,v.z);a.setXYZ(r,v.x,v.y,v.z);}}
  function patch(parent,col,points,z,depth){var shape=new T.Shape();points.forEach(function(p,i){if(i)shape.lineTo(p[0],p[1]);else shape.moveTo(p[0],p[1]);});shape.closePath();
   var g=new T.ExtrudeGeometry(shape,{depth:depth||.012,bevelEnabled:true,bevelSegments:1,steps:1,bevelSize:.007,bevelThickness:.006});return add(parent,g,M.cloth,col,0,0,z===undefined?.205:z);}
  // Strähne/Band: flacher, spitz zulaufender Schlauch entlang einer Kurve. nrm = Aussenrichtung je Stützpunkt.
  function strand(parent,pts,nrm,w,th,o){o=o||{};var rings=o.rings||(coarse?7:11),sides=o.sides||(coarse?6:8);
   var curve=new T.CatmullRomCurve3(pts),ncurve=new T.CatmullRomCurve3(nrm),P=[],idx=[],col=[];
   var rootW=o.root===undefined?.55:o.root,tipW=o.tip===undefined?.05:o.tip,under=o.round?1:.4,base=o.col||C.one,shade=o.shade||1,hl=o.hl===undefined?.38:o.hl;
   for(var i=0;i<=rings;i++){var t=i/rings,c=curve.getPoint(t),tan=curve.getTangent(t),nn=ncurve.getPoint(t).normalize(),bi=new T.Vector3().crossVectors(tan,nn).normalize();nn=new T.Vector3().crossVectors(bi,tan).normalize();
    var s=lerp(rootW,1,sm(t/.3))*(t<.45?1:lerp(tipW,1,o.blunt?Math.sqrt(Math.max(0,1-sq((t-.45)/.55))):1-Math.pow((t-.45)/.55,1.7)));
    for(var j=0;j<sides;j++){var a=j/sides*PI*2,ca=Math.cos(a),sa=Math.sin(a),h=(sa>0?sa:sa*under)*th*s;
     P.push(c.x+bi.x*ca*w*s+nn.x*h,c.y+bi.y*ca*w*s+nn.y*h,c.z+bi.z*ca*w*s+nn.z*h);
     var f=shade*(.84+.2*Math.max(0,sa))*(1+(o.flat?0:.3)*Math.exp(-sq((t-hl)/.15))*Math.max(0,sa))*(1-.1*t)*(1-.14*Math.abs(ca*ca*ca));
     col.push(base.r*f,base.g*f,base.b*f);
     if(i<rings){var q=i*sides+j,q1=i*sides+(j+1)%sides,b=q+sides,b1=q1+sides;idx.push(q,b,q1,q1,b,b1);}}}
   var g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();
   return add(parent,g,o.mat||M.hair,null);}
  // Teile in einem eigenen Achsensystem bauen (z zeigt entlang der Normalen) und direkt einhängen.
  function place(parent,pos,normal,roll,build){var g=new T.Group();g.position.copy(pos);g.lookAt(pos.clone().add(normal));g.rotateZ(roll||0);g.updateMatrix();build(g);
   g.children.slice().forEach(function(m){m.updateMatrix();m.geometry.applyMatrix4(new T.Matrix4().multiplyMatrices(g.matrix,m.matrix));m.position.set(0,0,0);m.rotation.set(0,0,0);m.scale.set(1,1,1);parent.add(m);});}

  // ---------- Beine: Oberschenkel, Kniegelenk, Unterschenkel mit Umschlag, Sneaker. Sohle exakt -0,54. ----------
  var KNEE=.19,ANK=.25,ll=group(root,'leg-left',-.145,.42,0),rl=group(root,'leg-right',.145,.42,0),knees=[],feet=[];
  function pantsTone(x,y,z,c){return c.copy(C.pants).multiplyScalar(1-.1*sm((-.2-y)/.2));}
  [ll,rl].forEach(function(g,side){var s=side?1:-1,k=group(g,'knee',0,-KNEE,0),ft=group(k,'ankle',0,-ANK,0);knees.push(k);feet.push(ft);
   function low(m){m.position.y+=KNEE;return m;}
   function shoe(m){m.position.y+=KNEE+ANK;return m;}   // Schuh hängt am Knöchelgelenk: Abrollen über Ferse und Zehen
   // Beide Enden am Knie sind Halbkugeln um denselben Drehpunkt: gebeugt bleibt das Gelenk geschlossen.
   add(g,loft([[-.292,0,0],[-.282,.046,.044],[-.25,.082,.078],[-.19,.103,.098],[-.10,.12,.11],[.04,.125,.115],[.07,0,0]],small),M.cloth,pantsTone);
   low(add(k,loft([[-.43,.07,.075],[-.39,.09,.085],[-.25,.10,.095],[-.19,.103,.098],[-.13,.082,.078],[-.098,.046,.044],[-.088,0,0]],small),M.cloth,function(x,y,z,c){
    return c.copy(C.pants).multiplyScalar(1-.1*sm((-.2-y)/.2)-.1*Math.exp(-sq((y+.2)/.03))*(z>0?1:.3));}));
   low(add(k,loft([[-.30,.088,.09],[-.297,.108,.112],[-.262,.111,.115],[-.255,.098,.10]],small),M.cloth,C.pantsDark));          // Umschlag
   shoe(add(ft,loft([[-.54,0,0,.07],[-.54,.146,.222,.07],[-.522,.152,.23,.07],[-.50,.15,.226,.07],[-.488,.14,.214,.07]],small),M.cloth,function(x,y,z,c){
    return c.copy(C.sole).multiplyScalar(y<-.525?.78:1);}));                                                                        // Sohle mit Profilrand
   shoe(add(ft,loft([[-.49,.14,.21,.07],[-.44,.145,.22,.07],[-.39,.13,.19,.06],[-.34,.10,.115,.005],[-.30,.085,.09,0],[-.29,0,0]],small),M.cloth,function(x,y,z,c){
    return c.copy(C.trim).multiplyScalar(1+.22*sm((z-.12)/.16));}));                                                                // Obermaterial
   shoe(oval(ft,M.cloth,C.sole,0,-.455,.215,.118,.05,.078));                                                                          // Zehenkappe
   shoe(add(ft,loft([[-.41,.062,.02,.135],[-.33,.07,.024,.10],[-.285,.058,.02,.07],[-.28,0,0,.07]],tiny),M.cloth,mul(C.cloth,.8)));   // Zunge
   for(var i=0;i<3;i++)shoe(tube(ft,[[-.07,-.355-i*.03,.115+i*.024],[0,-.34-i*.03,.145+i*.024],[.07,-.355-i*.03,.115+i*.024]],.0085,M.cloth,C.white,4));
   shoe(tube(ft,[[s*.135,-.455,.02],[s*.142,-.43,.10],[s*.12,-.425,.19]],.012,M.cloth,C.white,5));                                     // Seitenstreifen
   shoe(oval(ft,M.cloth,C.cloth,0,-.36,-.105,.04,.05,.02));                                                                           // Fersenlasche
  });

  // ---------- Rumpf ----------
  // Oberkörper hängt an einem Drehpunkt in der Taille: Vorlage, Gegendrehung der Schultern, Atmen.
  var upper=new T.Group();upper.name='upper-pivot';upper.position.y=.46;root.add(upper);var ub=group(upper,'upper',0,-.46,0);ub.add(head);
  var skirt=female&&cfg.outfit!==2,dress=skirt&&cfg.outfit===1,longSleeve=top===2||top===6;
  var torsoRows=[[.35,0,0],[.37,.19,.14],[.43,.225,.165],[.55,.24,.18],[.70,.255,.20],[.84,.285,.205],[.94,.29,.19],[1.01,.255,.15],[1.04,.16,.10],[1.045,0,0]];
  if(skirt)torsoRows=[[.57,0,0],[.57,.245,.185]].concat(torsoRows.filter(function(r){return r[0]>.57;}));
  var shirt=top===1?C.white:C.cloth,vest=top===1?C.trim:null,hem=skirt?.60:.41,bibTop=.50;
  var bodyRows=withRows(torsoRows,[hem,hem+.012,bibTop,bibTop+.01]);
  function torsoTone(x,y,z,c){var base=vest||shirt;
   if(top===4&&!skirt&&y<=bibTop)base=C.pants;else if(y<=hem)base=mix(base,C.dark,.2);
   return c.copy(base).multiplyScalar(1-.12*sm((.78-y)/.4)+.05*sm((y-.8)/.2));}
  var body=add(ub,loft(bodyRows),M.cloth,torsoTone);body.name='tailored-torso';
  add(ub,loft([[.96,.10,.08],[1.04,.11,.09],[1.10,.105,.09],[1.12,0,0]],small),M.skin,function(x,y,z,c){return c.copy(C.skin).multiplyScalar(.86);});
  tube(ub,[[-.13,1.01,.10],[-.09,.98,.15],[0,.965,.17],[.09,.98,.15],[.13,1.01,.10]],.021,M.cloth,top===1?C.white:C.trim,12);

  // ---------- Arme: Oberarm, Ellbogengelenk, Unterarm, Hände mit Fingern ----------
  var ELB=.2,la=group(ub,'arm-left',-.27,.94,0),ra=group(ub,'arm-right',.27,.94,0),elbows=[];
  [la,ra].forEach(function(g,side){var s=side?-1:1,sleeve=top===1?C.white:C.cloth,e=group(g,'elbow',0,-ELB,0);elbows.push(e);
   function low(m){m.position.y+=ELB;return m;}
   if(longSleeve){
    add(g,loft([[-.285,0,0],[-.275,.044,.042],[-.25,.076,.072],[-.2,.096,.09],[-.04,.115,.11],[.035,.08,.08],[.06,0,0]],small),M.cloth,sleeve);
    low(add(e,loft([[-.385,.066,.066],[-.36,.086,.084],[-.29,.088,.085],[-.2,.096,.09],[-.15,.076,.072],[-.125,.044,.042],[-.115,0,0]],small),M.cloth,function(x,y,z,c){
     return c.copy(sleeve).multiplyScalar(1-.1*Math.exp(-sq((y+.21)/.03)));}));
    low(add(e,loft([[-.395,.07,.07],[-.39,.092,.09],[-.352,.094,.092],[-.345,.08,.08]],small),M.cloth,C.trim));
   }else{
    add(g,loft([[-.276,0,0],[-.266,.04,.038],[-.243,.069,.065],[-.2,.088,.081],[-.08,.095,.09],[.015,.08,.08]],small),M.skin,C.skin);
    add(g,loft([[-.19,.095,.09],[-.17,.105,.10],[-.04,.115,.11],[.035,.08,.08],[.06,0,0]],small),M.cloth,sleeve);
    add(g,loft([[-.20,.098,.093],[-.196,.112,.107],[-.168,.113,.108],[-.162,.10,.096]],small),M.cloth,top===1?mul(C.white,.82):C.trim);
    low(add(e,loft([[-.37,.06,.06],[-.29,.078,.075],[-.2,.088,.081],[-.157,.069,.065],[-.134,.04,.038],[-.124,0,0]],small),M.skin,C.skin));
   }
   low(add(e,loft([[-.485,0,0,.012],[-.475,.05,.052,.018],[-.44,.078,.064,.022],[-.39,.076,.064,.018],[-.35,.06,.055,.01]],small),M.skin,function(x,y,z,c){
    return c.copy(C.skin).multiplyScalar(y<-.46?.9:1);}));
   for(var f=0;f<4;f++)low(oval(e,M.skin,C.skin,s*.012,-.482,-.03+f*.027,.024,.03,.0155,0,0,0,tiny));                              // Finger
   low(tube(e,[[s*.05,-.385,.04],[s*.088,-.41,.058],[s*.086,-.445,.062]],.028,M.skin,C.skin,5));                                    // Daumen
  });

  // ---------- Oberteile ----------
  function button(x,y,z,col,r){oval(ub,M.gloss,col||C.gold,x,y,z,r||.021,r||.021,.011,0,0,0,tiny);}
  function star(cx,cy,r,col){var pts=[];for(var i=0;i<10;i++){var a=PI/2+i*PI/5,rr=i%2?r*.45:r;pts.push([cx+Math.cos(a)*rr,cy+Math.sin(a)*rr]);}patch(ub,col,pts,.198,.008);}
  if(top===0){star(.095,.80,.05,C.white);
  }else if(top===1||top===2){
   patch(ub,C.white,[[-.10,1.01],[0,.77],[.10,1.01]]);
   [-1,1].forEach(function(s){patch(ub,top===1?mul(C.trim,1.35):C.trim,[[s*.095,1.01],[s*.18,.94],[s*.11,.82],[s*.025,.90]],.21);});
   for(var by=.50;by<.76;by+=.115)button(top===1?0:.03,by,.212-.03*sm((.6-by)/.2));
   tube(ub,[[.07,.70,.203],[.15,.70,.195]],.008,M.cloth,top===1?mul(C.trim,.6):C.trim,3);                                         // Brusttasche
   if(top===2){tube(ub,[[0,.76,.214],[.005,.44,.19]],.007,M.cloth,C.trim,6);
    [-1,1].forEach(function(s){patch(ub,C.trim,[[s*.07,.50],[s*.19,.51],[s*.19,.47],[s*.07,.46]],.185,.01);});}                  // Taschenklappen
  }else if(top===3){
   // Farbbänder auf genau derselben Geometrie, ohne neue Dicke/Zeichenaufrufe.
   var stripeY=torsoRows.map(function(r){return r[0];});for(var band=.35;band<1.045;band+=1/15)if(band>torsoRows[0][0])stripeY.push(band);
   stripeY.sort(function(a,b){return a-b;});var stripeGeo=loft(stripeY.map(function(y){return profile(torsoRows,y);}));
   var geo=stripeGeo.toNonIndexed(),scol=[],sp=geo.attributes.position;stripeGeo.dispose();
   for(var i=0;i<sp.count;i+=3){var sy=(sp.getY(i)+sp.getY(i+1)+sp.getY(i+2))/3,sc=((Math.floor((sy-.35)*15)&1)?C.cloth:C.white).clone().multiplyScalar(1-.12*sm((.78-sy)/.4));for(var j=0;j<3;j++)scol.push(sc.r,sc.g,sc.b);}
   geo.setAttribute('color',new T.Float32BufferAttribute(scol,3));body.geometry.dispose();body.geometry=geo;
  }else if(top===4){
   patch(ub,C.pants,[[-.13,.48],[-.13,.80],[.13,.80],[.13,.48]]);
   patch(ub,C.pantsDark,[[-.07,.60],[-.07,.72],[.07,.72],[.07,.60]],.214,.006);                                                    // Latztasche
   [-1,1].forEach(function(s){tube(ub,[[s*.11,.78,.22],[s*.13,.93,.18],[s*.16,1.02,.08],[s*.15,1.03,-.06],[s*.11,.86,-.19],[s*.09,.52,-.175]],.027,M.cloth,C.pants,12);button(s*.11,.79,.238);});
  }else if(top===5){
   // Strickschal: gerippter Ring und zwei Enden mit Fransen.
   add(ub,loft([[.955,.14,.12],[.975,.19,.165],[1.02,.2,.175],[1.065,.185,.16],[1.08,.13,.11]],n,function(x,y,z,a){var k=1+.03*Math.sin(a*14);return [x*k,y+.012*Math.sin(a*14+1),z*k];}),M.cloth,function(x,y,z,c){
    return c.copy(C.trim).multiplyScalar(1.15+.3*Math.sin(Math.atan2(x,z)*14));});
   [[-.075,.66,.085],[.03,.74,.07]].forEach(function(e,k){strand(ub,[V(e[0]+.02,1.0,.16),V(e[0],.9,.2),V(e[0]-.01,e[1]+.08,.215),V(e[0]-.015,e[1],.21)],[V(0,.2,1),V(0,0,1),V(0,0,1),V(0,0,1)],e[2],.022,{mat:M.cloth,col:mul(C.trim,k?1.3:1.1),root:1,tip:.9,flat:1,round:1});
    for(var f=-2;f<=2;f++)tube(ub,[[e[0]-.015+f*.03,e[1]+.012,.212],[e[0]-.015+f*.034,e[1]-.045,.208]],.0075,M.cloth,C.white,2);});
  }else if(top===6){
   add(ub,loft([[.80,.13,.05,-.13],[.92,.23,.13,-.13],[1.08,.225,.13,-.12],[1.17,.13,.085,-.11],[1.185,0,0,-.11]],small),M.cloth,function(x,y,z,c){return c.copy(C.cloth).multiplyScalar(.74+.2*sm((y-.85)/.3));});
   tube(ub,[[-.15,1.03,.06],[-.11,1.0,.15],[0,.985,.18],[.11,1.0,.15],[.15,1.03,.06]],.034,M.cloth,mul(C.cloth,.8),12);             // Kapuzenkragen
   patch(ub,C.trim,[[-.14,.50],[-.105,.645],[.105,.645],[.14,.50]]);
   [-1,1].forEach(function(s){tube(ub,[[s*.055,.97,.185],[s*.05,.88,.212],[s*.045,.79,.216]],.009,M.cloth,C.white,5);oval(ub,M.gloss,C.gold,s*.045,.775,.217,.012,.02,.012,0,0,0,tiny);});
  }else if(top===7){
   [.46,.58,.70,.82,.93].forEach(function(dy,row){if(dy<=hem+.03)return;var pr=profile(torsoRows,dy);for(var k=0;k<8;k++){var a=(k+(row%2)*.5)*PI/4;
     oval(ub,M.cloth,C.white,Math.sin(a)*pr[1]*1.0,dy,Math.cos(a)*pr[2]*1.0,.03,.03,.008,0,a,0,tiny);}});
  }
  if(skirt){var sy0=dress?.14:.32,sc0=dress?C.cloth:C.trim,sc1=dress?C.trim:mul(C.trim,.72);
   add(root,loft(withRows([[sy0,0,0],[sy0,.345,.235],[sy0+.035,.35,.24],[.46,.29,.205],[.54,.255,.19],[.57,.245,.185],[.61,.25,.19],[.615,0,0]],[sy0+.05,sy0+.062,sy0+.12,sy0+.2]),coarse?30:40,function(x,y,z,a){
     var f=1+.06*Math.cos(a*10)*sm((.57-y)/(.57-sy0));return [x*f,y,z*f];}),M.cloth,function(x,y,z,c){
     var pleat=.5+.5*Math.cos(Math.atan2(x,z)*10);return c.copy(y<sy0+.056?sc1:sc0).multiplyScalar((.8+.26*pleat*sm((.57-y)/.2))*(y>.57?.78:1));});
   if(dress){add(root,loft([[.555,.25,.19],[.56,.262,.2],[.60,.262,.2],[.605,.25,.19]],n),M.cloth,C.trim);
    [-1,1].forEach(function(s){oval(root,M.cloth,mul(C.trim,1.25),.13+s*.045,.58,.185,.05,.032,.018,0,0,s*.35,tiny);});oval(root,M.cloth,C.trim,.13,.58,.2,.02,.022,.015,0,0,0,tiny);}
  }

  // ---------- Kopf: modellierte Form mit kleiner Stupsnase, Wangenröte und Stirnschatten ----------
  var faceRows=[[0,0,0],[.018,.13,.11],[.055,.23,.18],[.12,.32,.23],[.22,.385,.275],[.34,.41,.30],[.46,.405,.302],[.59,.38,.28],[.70,.32,.235],[.79,.21,.16],[.83,.09,.07],[.84,0,0]];
  var faceCurve=new T.CatmullRomCurve3(faceRows.map(function(r){return V(r[1],r[0],r[2]);}));
  faceRows=faceCurve.getPoints(42).map(function(v){return [v.y,Math.max(0,v.x),Math.max(0,v.z)];});
  function nose(x,y){return .05*Math.exp(-x*x/.0021-sq(y-.30)/.0026);}
  function front(x,y){var r=profile(faceRows,y);return r[2]*Math.sqrt(Math.max(.01,1-x*x/(r[1]*r[1]||1)))+nose(x,y);}
  var faceDense=[];for(var fy=0;fy<.84;fy+=coarse?.03:.02)faceDense.push(profile(faceRows,fy));faceDense.push(faceRows[faceRows.length-1]);
  var faceGeo=loft(faceDense,coarse?24:32,function(x,y,z,a){if(Math.cos(a)>0)z+=nose(x,y)*Math.pow(Math.cos(a),8);return [x,y,z];});
  var headMesh=add(head,faceGeo,M.skin,function(x,y,z,c){c.copy(C.skin);if(z<=0)return c;
   var w=.3*Math.exp(-sq((Math.abs(x)-.245)/.085)-sq((y-.25)/.058))+.14*Math.exp(-x*x/.004-sq(y-.30)/.004);
   return c.lerp(C.rosy,w).multiplyScalar((1-.13*sm((y-.60)/.1))*(1-.1*sm((.07-y)/.07)));});
  headMesh.name='sculpted-head';
  [-1,1].forEach(function(s){oval(head,M.skin,C.skin,s*.392,.33,0,.058,.086,.055);oval(head,M.skin,C.blush,s*.426,.325,.022,.02,.05,.026);oval(head,M.skin,mix(C.skin,C.blush,.5),s*.415,.275,.012,.03,.032,.03,0,0,0,tiny);});
  var browShade=female?.5:.46;
  [-1,1].forEach(function(s){var bp=[[.06,.556],[.125,.59],[.19,.598],[.255,.572]].map(function(p){return V(s*p[0],p[1],front(s*p[0],p[1])+.013);});
   strand(head,bp,bp.map(function(){return V(0,0,1);}),female?.017:.023,.011,{shade:browShade,flat:1,root:.75,tip:.25,rings:8,sides:6});});
  var mouth=group(head,'smile',0,0,0);
  var mp=[[-.082,.212],[-.045,.185],[0,.177],[.045,.185],[.082,.212]].map(function(p){return V(p[0],p[1],front(p[0],p[1])+.008);});
  strand(mouth,mp,mp.map(function(){return V(0,0,1);}),.0135,.012,{mat:M.skin,col:C.lip,flat:1,root:.3,tip:.3,rings:12,sides:6,round:1});
  tube(mouth,[[-.036,.164,front(-.036,.164)+.006],[0,.157,front(0,.157)+.008],[.036,.164,front(.036,.164)+.006]],.009,M.skin,C.blush,6);

  // ---------- Augen: gross, mit Irisverlauf, zwei Glanzpunkten, Lidstrich und Wimpern ----------
  var eyes=[],ERX=.098,ERY=.104;
  [-1,1].forEach(function(s){var x=s*.158,y=.418,z=front(x,y),eg=group(head,'eye',x,y,z-.012);eg.rotation.y=s*.25;eyes.push(eg);
   oval(eg,M.gloss,function(px,py,pz,c){return c.copy(C.white).multiplyScalar(py>.35?1-.32*sm((py-.35)/.5):1);},0,0,0,ERX,ERY,.03);
   oval(eg,M.gloss,function(px,py,pz,c){var r=Math.sqrt(px*px+py*py);return c.copy(C.iris).multiplyScalar(r>.82?.34:(.62+.5*sm((.55-py)/1.3))*(1+.35*sm((-py-.1)/.7)));},-s*.006,-.006,.024,.064,.074,.012);
   oval(eg,M.gloss,lin(0x14121b),-s*.006,-.004,.033,.031,.04,.007);
   oval(eg,M.gloss,C.one,-.024,.03,.04,.021,.023,.006,0,0,0,tiny);oval(eg,M.gloss,C.one,.022,-.034,.039,.0095,.0105,.004,0,0,0,tiny);
   var lid=[],ln=[];for(var i=0;i<=8;i++){var a=PI*(.06+.88*i/8),ex=s*Math.cos(a)*ERX*1.02,ey=Math.sin(a)*ERY*.98;lid.push(V(-ex,ey-.004,.012+.02*Math.sin(a)));ln.push(V(0,.25,1));}
   lid.push(V(s*(ERX+.022),ERY*.2+(female?.022:.004),.004));ln.push(V(0,.25,1));                                                      // innen -> aussen, Schwung am Ende
   strand(eg,lid,ln,.0125,.011,{mat:M.gloss,col:C.dark,flat:1,root:.4,tip:.12,rings:14,sides:6,round:1});
   if(female)[[.9,.52,.05,.05],[.99,.3,.055,.03]].forEach(function(l){var bx=s*ERX*l[0],by=ERY*l[1];
    strand(eg,[V(bx,by,.016),V(bx+s*l[2]*.6,by+l[3]*.7,.014),V(bx+s*l[2],by+l[3],.008)],[V(0,0,1),V(0,0,1),V(0,0,1)],.007,.006,{mat:M.gloss,col:C.dark,flat:1,root:1,tip:.1,rings:4,sides:5,round:1});});
   var low=[];for(var k=0;k<=6;k++){var b=PI*(1.2+.6*k/6);low.push([Math.cos(b)*ERX*1.0,Math.sin(b)*ERY*1.0,.008]);}
   tube(eg,low,.0045,M.gloss,C.skinDark,8);
  });

  // ---------- Haare ----------
  var HC=[0,.435,-.035],HR=[.435,.455,.345];
  function skull(th,ph,lift){var k=1+(lift||0);return V(HR[0]*k*Math.sin(ph)*Math.sin(th),HC[1]+HR[1]*k*Math.cos(ph),HC[2]+HR[2]*k*Math.sin(ph)*Math.cos(th));}
  function skullN(th,ph){return V(Math.sin(ph)*Math.sin(th)/HR[0],Math.cos(ph)/HR[1],Math.sin(ph)*Math.cos(th)/HR[2]).normalize();}
  function lockOn(path,w,th,o){return strand(head,path.map(function(p){return skull(p[0],p[1],p[2]);}),path.map(function(p){return skullN(p[0],p[1]);}),w,th,o);}
  function ridge(th,ph){return Math.abs(Math.sin(th*7+1.25*ph+.6*Math.sin(th*3+ph*2)));}
  function hairEnd(th){var f=Math.max(0,Math.cos(th)),nape=female?2.5:2.4,e=nape-(nape-.92)*sm((f-.12)/.72)+.05*Math.sin(3*th+.8)*f;
   var d=Math.abs(Math.abs(th)-1.52);if(d<.34)e=Math.min(e,1.6+2.1*d);
   return e+.16*(ridge(th,e)-.55)*sm((Math.abs(th)-1.75)/.3);}
  // Kopfhaar: geschlossene Kappe mit Strähnenrillen vom Wirbel aus, Glanzband und Ohrbogen.
  function hairShell(){var cols=coarse?40:64,rows=coarse?10:16,p=[],c=[],idx=[];
   for(var i=0;i<=rows;i++)for(var j=0;j<=cols;j++){var th=-PI+j/cols*PI*2,t=i/rows,ph=t*hairEnd(th),rr=ridge(th,ph);
    var k=1+.036*(1-.85*sm((t-.76)/.24))+.022*sm((ph-.16)/.5)*(rr-.5),sp=Math.sin(ph);
    p.push(HR[0]*k*sp*Math.sin(th),HC[1]+HR[1]*k*Math.cos(ph),HC[2]+HR[2]*k*sp*Math.cos(th));
    var f=(.8+.26*rr)*(1+.32*Math.exp(-sq((ph-.6)/.17))*(.35+.65*rr))*(1-.12*sm((ph-1.5)/.8));c.push(f,f,f);
    if(i<rows&&j<cols){var a=i*(cols+1)+j,b=a+cols+1;idx.push(a,b,a+1,a+1,b,b+1);}}
   var g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setIndex(idx);g.computeVertexNormals();smoothSeam(g,cols,rows+1);return g;}
  // Haarmasse (Bob, lang): geschlossener Körper mit Rillen und Strähnenspitzen; vorne fürs Gesicht ausgespart.
  function hairMass(rows,zc,limit){var yb=rows[1][0],yt=rows[rows.length-1][0];
   var g=loft(rows,coarse?36:56,function(x,y,z,a,i){var rr=Math.abs(Math.sin(a*9+1.4*Math.sin(a*2+y*5)+y*3)),k=1+.045*(rr-.5);x*=k;z=zc+(z-zc)*k;
    if(i>0&&y<yb+.1)y-=.075*rr*(1-(y-yb)/.1);var lim=limit(Math.abs(x),y);if(z>lim)z=lim;return [x,y,z];});
   return ink(g,function(x,y,z,c){var a=Math.atan2(x,z-zc),rr=Math.abs(Math.sin(a*9+1.4*Math.sin(a*2+y*5)+y*3)),f=(.76+.28*rr)*(1-.14*sm((yt-y)/(yt-yb)))*(1+.22*Math.exp(-sq((y-.2)/.09))*rr);return c.setRGB(f,f,f);});}
  var covered=style===0||style===3||style===7;
  add(head,hairShell(),M.hair,null);
  // Pony: einzelne, überlappende Strähnen vom Scheitel in die Stirn.
  if(female){
   [[-1.05,-.6,1.44,.08],[-.72,-.32,1.31,.09],[-.38,-.06,1.25,.095],[-.03,.2,1.2,.098],[.31,.42,1.17,.092],[.64,.64,1.27,.088],[1.02,.86,1.44,.08]].forEach(function(l,k){
    if(covered)lockOn([[l[0],1.1,.012],[l[0],1.17,.03],[l[0],l[2]-.04,.036],[l[0],l[2]+.03,.022]],l[3]*.8,.018,{shade:.94+.05*(k%2),hl:.5});
    else lockOn([[l[1],.36,.03],[lerp(l[1],l[0],.55),.8,.078],[lerp(l[1],l[0],.92),l[2]-.2,.07],[l[0],l[2],.034]],l[3],.034,{shade:.94+.06*(k%2)});});
   // Seitensträhnen rahmen das Gesicht; bei hochgebundenem Haar kürzer.
   if(hs!==3)[-1,1].forEach(function(s){var longer=hs===2;lockOn([[s*1.0,.9,.05],[s*1.13,1.4,.075],[s*1.17,longer?1.9:1.72,.07],[s*1.12,longer?2.25:1.98,.05]],.05,.03,{shade:.9});});
  }else{
   [[-.95,-.62,1.3,.08],[-.6,-.3,1.1,.088],[-.26,.02,1.02,.092],[.08,.34,.98,.092],[.42,.62,1.04,.088],[.78,.86,1.2,.082],[1.06,1.0,1.36,.07]].forEach(function(l,k){
    if(covered)lockOn([[l[0],1.1,.012],[l[0],1.17,.03],[l[0],Math.max(1.24,l[2]+.1),.034],[l[0]-.05,Math.max(1.3,l[2]+.18),.02]],l[3]*.8,.018,{shade:.94+.05*(k%2),hl:.5});
    else lockOn([[l[1],.3,.03],[lerp(l[1],l[0],.5),.68,.085],[lerp(l[1],l[0],.9),l[2]-.14,.08],[l[0]-.06,l[2],.045]],l[3],.036,{shade:.94+.06*(k%2)});});
   // Tolle: Strähnen vom Hinterkopf über den Scheitel nach vorn.
   if(!covered&&style!==4)[[-.55,.085,.62],[-.12,.095,.7],[.3,.095,.72],[.72,.085,.62]].forEach(function(u,k){
    lockOn([[u[0]+PI,.5,.03],[u[0]+PI,.16,.085],[u[0]+.1,.2,.13],[u[0]+.2,u[2]-.2,.135],[u[0]+.28,u[2],.1]],u[1],.04,{shade:1+.05*(k%2),hl:.5,root:.7});});
  }
  function tie(x,y,z,r){oval(head,M.cloth,C.trim,x,y,z,r,r*.42,r,0,0,0,small);}
  if(female&&hs===0){
   // Geflochtene Zöpfe: versetzte Knoten, Haargummi, Quaste.
   [-1,1].forEach(function(s){var path=new T.CatmullRomCurve3([V(s*.4,.26,-.07),V(s*.445,.1,-.03),V(s*.44,-.09,.03),V(s*.41,-.27,.07)]),N=coarse?6:8;
    for(var i=0;i<N;i++){var t=i/(N-1),pt=path.getPoint(t),r=lerp(.088,.058,t),zig=(i%2?1:-1)*.016;
     oval(head,M.hair,function(px,py,pz,c){var f=(i%2?1.06:.9)*(.84+.22*Math.max(0,pz*.6+py*.5)+.2*Math.abs(Math.sin(px*5+py*3)));return c.setRGB(f,f,f);},pt.x+s*zig,pt.y,pt.z+zig*.5,r,r*.82,r*.92,0,0,s*(i%2?.5:-.5),coarse?8:10);}
    tie(s*.405,.235,-.065,.082);var e=path.getPoint(1);tie(e.x,e.y-.03,e.z,.052);
    for(var q=-1;q<=1;q++)strand(head,[V(e.x,e.y-.04,e.z),V(e.x+q*.03,e.y-.1,e.z+.012),V(e.x+q*.055,e.y-.165,e.z+.016)],[V(0,0,1),V(0,0,1),V(0,0,1)],.03,.026,{round:1,root:.8,shade:.95,rings:5});});
  }else if(female&&hs===1){
   // Pferdeschwanz: Bündel aus Strähnen, das vom Haargummi nach hinten fällt.
   tie(0,.66,-.36,.105);
   [[0,0,.13],[-.09,.02,.1],[.09,.02,.1],[-.045,-.03,.11],[.05,-.04,.1],[0,.03,.09]].forEach(function(l,k){
    strand(head,[V(l[0]*.3,.67,-.37),V(l[0]*.8,.62+l[1],-.56),V(l[0]*1.3,.36+l[1],-.63+l[1]),V(l[0]*1.2,.1+l[1]*2,-.55),V(l[0]*.9,-.1+l[1]*3,-.43)],[V(0,.6,-1),V(0,.5,-1),V(0,0,-1),V(0,-.2,-1),V(0,-.3,-1)],l[2],.085,{round:1,root:.5,shade:.92+.06*(k%3),hl:.3});});
  }else if(female&&hs===2){
   add(head,hairMass([[-.36,0,0,-.2],[-.34,.2,.09,-.2],[-.3,.335,.15,-.2],[-.1,.4,.19,-.19],[.15,.435,.225,-.17],[.4,.44,.25,-.15],[.6,.32,.2,-.14],[.62,0,0,-.14]],-.17,function(ax,y){
    return y>.02?(ax>.335?.105:-.06):(ax>.2?.11:-.1);}),M.hair,null);
  }else if(female&&hs===3){
   add(head,hairMass([[.015,0,0,-.05],[.03,.35,.25,-.05],[.085,.455,.33,-.05],[.25,.48,.355,-.045],[.45,.465,.345,-.04],[.62,.38,.28,-.04],[.64,0,0,-.04]],-.045,function(ax,y){
    return ax>.345?.125:-.06;}),M.hair,null);
  }else if(female&&hs===4&&!covered){
   // Dutt: spiralig gerillter Knoten mit Haargummi und zwei losen Strähnen.
   var bun=new T.SphereGeometry(1,coarse?16:24,coarse?10:14),bp2=bun.attributes.position;
   for(var bi=0;bi<bp2.count;bi++){var bx=bp2.getX(bi),by2=bp2.getY(bi),bz=bp2.getZ(bi),br=1+.07*Math.sin(Math.atan2(bz,bx)*6+by2*5);bp2.setXYZ(bi,bx*br,by2,bz*br);}
   bun.computeVertexNormals();
   add(head,bun,M.hair,function(px,py,pz,c){var f=.82+.26*Math.abs(Math.sin(Math.atan2(pz,px)*3+py*2.5))+.16*sm(py);return c.setRGB(f,f,f);},0,.9,-.13,.155,.135,.15);
   tie(0,.8,-.11,.115);
   [-1,1].forEach(function(s){lockOn([[s*2.5,1.75,.04],[s*2.42,2.1,.06],[s*2.5,2.4,.07]],.035,.024,{shade:.9,round:1});});
  }

  // ---------- Kopfbedeckungen und Accessoires ----------
  // Kuppel über dem Haar: k(th,ph) skaliert den Radius, col(th,ph,c) färbt.
  function dome(endPhi,scaleFn,colFn,m){var cols=coarse?28:40,rows=coarse?8:12,p=[],c=[],idx=[];
   for(var i=0;i<=rows;i++)for(var j=0;j<=cols;j++){var th=-PI+j/cols*PI*2,ph=i/rows*endPhi,k=scaleFn(th,ph),sp=Math.sin(ph);
    p.push(HR[0]*k*sp*Math.sin(th),HC[1]+HR[1]*k*Math.cos(ph),HC[2]+HR[2]*k*sp*Math.cos(th));var cc=colFn(th,ph,tmp);c.push(cc.r,cc.g,cc.b);
    if(i<rows&&j<cols){var a=i*(cols+1)+j,b=a+cols+1;idx.push(a,b,a+1,a+1,b,b+1);}}
   var g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setIndex(idx);g.computeVertexNormals();smoothSeam(g,cols,rows+1);return add(head,g,m||M.cloth,null);}
  if(style===0){
   // Basecap: hohe Front, sechs Bahnen mit Nähten und Ösen, Knopf, gebogener Schirm aus einem Stück, Emblem.
   var capK=function(th,ph){var f=Math.max(0,Math.cos(th));return 1.1+.045*f*f*Math.exp(-sq((ph-.78)/.34));};
   dome(1.22,capK,function(th,ph,c){var d=Math.abs(Math.sin(th*3));
    return c.copy(C.cloth).multiplyScalar((1-.34*Math.exp(-sq(d/.04)))*(1-.12*sm((ph-.55)/.6))*(ph>1.14?.72:1)*(1+.1*Math.exp(-sq((ph-.5)/.25))));});
   // Schirm: geschlossene, gewölbte Platte, die am Kappenrand ansetzt.
   (function(){var cols=coarse?14:24,rv=coarse?4:6,loop=2*(rv+1),P=[],idx=[],col=[],thm=1.22;
    for(var i=0;i<=cols;i++){var u=i/cols*2-1,th=u*thm,L=.34*Math.pow(Math.cos(u*PI/2),.5),r=skull(th,1.16,capK(th,1.16)-1),dx=Math.sin(th)*.5,dz=Math.cos(th)*.4+.6,dl=Math.sqrt(dx*dx+dz*dz);
     for(var j=0;j<loop;j++){var upper=j<=rv,v=upper?j/rv:(loop-1-j)/rv,y=r.y-.012-.075*v-.035*v*v-.07*u*u*v-(upper?0:.02*Math.sin(Math.min(1,v*1.4)*PI/2+.3));
      P.push(r.x+dx/dl*L*v-(upper?0:.004*u),y,r.z+dz/dl*L*v-(upper?0:.012*v));var k=upper?1.05-.2*v+.16*Math.exp(-sq((v-.55)/.2)):.58;col.push(C.trim.r*k,C.trim.g*k,C.trim.b*k);
      if(i<cols){var q=i*loop+j,q1=i*loop+(j+1)%loop;idx.push(q,q1,q+loop,q1,q1+loop,q+loop);}}}
    var g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();add(head,g,M.cloth,null);})();
   oval(head,M.cloth,mul(C.cloth,.7),0,HC[1]+HR[1]*1.1+.006,HC[2],.04,.02,.04,0,0,0,tiny);
   [-1,1].forEach(function(s){[.52,1.57].forEach(function(et){place(head,skull(s*et,.5,capK(s*et,.5)-1+.004),skullN(s*et,.5),0,function(g){oval(g,M.cloth,mul(C.cloth,.42),0,0,0,.013,.013,.005,0,0,0,tiny);});});});
   place(head,skull(0,.8,capK(0,.8)-1+.006),skullN(0,.8),0,function(g){oval(g,M.cloth,C.white,0,0,0,.07,.058,.012,0,0,0,small);
    var pts=[];for(var i=0;i<10;i++){var a=PI/2+i*PI/5,rr=i%2?.02:.044;pts.push([Math.cos(a)*rr,Math.sin(a)*rr]);}patch(g,C.cloth,pts,.008,.006);});
  }else if(style===7){
   // Wollmütze: Rippen, umgeschlagener Rand, Bommel.
   dome(1.12,function(th,ph){return 1.1+.012*Math.sin(th*20)+.05*Math.exp(-sq(ph/.5));},function(th,ph,c){return c.copy(C.pants).multiplyScalar(1+.22*Math.sin(th*20));});
   add(head,loft([[.6,.4,.31,-.035],[.602,.5,.4,-.035],[.66,.505,.405,-.035],[.72,.49,.39,-.035],[.722,.42,.33,-.035]],coarse?32:48,function(x,y,z,a){var k=1+.014*Math.sin(a*24);return [x*k,y,(z+.035)*k-.035];}),M.cloth,function(x,y,z,c){
    return c.copy(C.pants).multiplyScalar(.9+.28*Math.sin(Math.atan2(x,z+.035)*24));});
   var pom=new T.SphereGeometry(1,coarse?10:14,coarse?8:10),pp=pom.attributes.position;
   for(var pi=0;pi<pp.count;pi++){var b1=1+.09*Math.sin(pp.getX(pi)*9+pp.getY(pi)*7)*Math.cos(pp.getZ(pi)*8);pp.setXYZ(pi,pp.getX(pi)*b1,pp.getY(pi)*b1,pp.getZ(pi)*b1);}
   pom.computeVertexNormals();add(head,pom,M.cloth,function(px,py,pz,c){return c.copy(C.white).multiplyScalar(.82+.2*sm(py+.3));},0,1.03,-.035,.11,.105,.11);
  }else if(style===3){
   // Hut: geschwungene Krempe, eingedrückte Krone, Band mit Schleife.
   var felt=lin(0x7a5238);
   add(head,loft([[.688,0,0,-.035],[.69,.56,.47,-.035],[.71,.585,.495,-.035],[.725,.57,.48,-.035],[.72,.3,.26,-.035]],coarse?28:40,function(x,y,z,a){var r=Math.sqrt(x*x+sq(z+.035));return [x,y+.07*sm((r-.33)/.26)*Math.cos(a*2+PI)*.5+.03*sm((r-.33)/.26),z];}),M.cloth,function(x,y,z,c){
    return c.copy(felt).multiplyScalar(.82+.2*sm((Math.sqrt(x*x+z*z)-.3)/.25));});
   add(head,loft([[.71,.315,.27,-.035],[.8,.31,.265,-.035],[.93,.285,.24,-.035],[.985,.25,.205,-.035],[1.0,.14,.1,-.035],[1.0,0,0,-.035]],coarse?24:32,function(x,y,z){
    return [x,y-(y>.9?.045*Math.exp(-x*x/.012)*sm((y-.9)/.08):0),z];}),M.cloth,function(x,y,z,c){return c.copy(felt).multiplyScalar(.9+.16*sm((y-.72)/.3));});
   add(head,loft([[.735,.322,.277,-.035],[.74,.33,.284,-.035],[.81,.325,.28,-.035],[.815,.317,.272,-.035]],coarse?24:32),M.cloth,C.cloth);
   [-1,1].forEach(function(s){oval(head,M.cloth,mul(C.cloth,.8),.3+s*.012,.775,.1+s*.05,.015,.035,.05,0,0,0,tiny);});oval(head,M.cloth,mul(C.cloth,.6),.31,.775,.1,.018,.022,.022,0,0,0,tiny);
  }else if(style===4){
   // Krone: Reif mit fünf Zacken, Kugelspitzen und Edelsteinen.
   var cs=coarse?20:40;
   add(head,loft([[.8,.262,.218,-.035],[.845,.268,.224,-.035],[.9,.285,.24,-.035],[.9,.255,.212,-.035],[.8,.238,.196,-.035]],cs,function(x,y,z,a,i){
    return (i===2||i===3)?[x,y+.11*Math.pow(.5+.5*Math.cos(a*5),1.6),z]:[x,y,z];}),M.gloss,function(x,y,z,c){return c.copy(C.gold).multiplyScalar(.85+.4*sm((y-.8)/.2));});
   add(head,loft([[.79,.266,.222,-.035],[.795,.276,.232,-.035],[.825,.276,.232,-.035],[.83,.266,.222,-.035]],coarse?20:32),M.gloss,mul(C.gold,.8));
   var gems=[0xd8364a,0x2f7fd8,0x34a86b,0xd8364a,0x9a4fd0];
   for(var ci=0;ci<5;ci++){var ca=ci*PI*2/5,cx=Math.sin(ca),cz=Math.cos(ca);
    oval(head,M.gloss,C.gold,cx*.272,1.025,cz*.228-.035,.026,.026,.026,0,0,0,tiny);
    oval(head,M.gloss,lin(gems[ci]),cx*.282,.86,cz*.238-.035,.026,.03,.014,0,ca,0,tiny);}
  }else if(style===1){
   // Blumenkranz: Ranke, Blätter und Blüten mit fünf Blütenblättern.
   var vine=[],leaf=lin(0x4f9a4a),fcols=[C.white,C.cloth,lin(0xffc94d),C.white,lin(0xff9bb8),C.cloth,lin(0xb78cff)];
   for(var vi=0;vi<=24;vi++){var va=vi/24*PI*2,vp=skull(va,1.02+.04*Math.sin(va*3),.11);vine.push([vp.x,vp.y,vp.z]);}
   tube(head,vine,.017,M.cloth,leaf,coarse?24:40);
   for(var fi=0;fi<7;fi++){var fa=-2.35+fi*.78,fph=1.0+.04*Math.sin(fa*3);
    place(head,skull(fa,fph,.135),skullN(fa,fph),fi*.7,function(g){
     for(var pe=0;pe<5;pe++){var pa=pe*PI*2/5;oval(g,M.cloth,function(px,py,pz,c){return c.copy(fcols[fi]).multiplyScalar(.82+.24*sm(px*.5+.5));},Math.cos(pa)*.058,Math.sin(pa)*.058,0,.05,.036,.018,0,0,pa,micro);}
     oval(g,M.gloss,C.gold,0,0,.016,.03,.03,.02,0,0,0,micro);});
    place(head,skull(fa+.39,fph+.02,.115),skullN(fa+.39,fph),fi*1.3,function(g){oval(g,M.cloth,leaf,0,0,0,.06,.026,.012,0,0,0,micro);oval(g,M.cloth,mul(leaf,.75),.04,.036,0,.042,.02,.01,0,0,.9,micro);});}
  }else if(style===2||style===6){
   // Brille/Sonnenbrille: Fassung, Steg, Bügel bis zum Ohr; Sonnenbrille mit getönten Gläsern.
   var frame=style===6?C.dark:lin(0x3a2f2a);
   [-1,1].forEach(function(s){var ex=s*.158,ey=.418,ez=front(ex,ey)+.05;
    add(head,new T.TorusGeometry(.118,.014,coarse?5:7,coarse?16:24),M.gloss,frame,ex,ey,ez,1,.96,1,0,s*.25,0);
    if(style===6)oval(head,M.gloss,function(px,py,pz,c){return c.copy(lin(0x1d1c26)).lerp(lin(0x5a6a86),sm((py+.2)/1.2)*.7);},ex,ey,ez-.004,.108,.103,.01,0,s*.25,0);
    tube(head,[[s*.27,.44,ez-.03],[s*.36,.445,.16],[s*.425,.43,.03],[s*.43,.4,-.04]],.011,M.gloss,frame,8);});
   tube(head,[[-.05,.435,front(.05,.435)+.045],[0,.448,front(0,.445)+.055],[.05,.435,front(.05,.435)+.045]],.012,M.gloss,frame,6);
  }else if(style===5){
   // Kopfhörer: gepolsterter Bügel, Muscheln mit Polsterring.
   var bandPts=[];for(var hi=0;hi<=12;hi++){var hp=-1.3+hi/12*2.6,hv=skull(hp<0?-PI/2:PI/2,Math.abs(hp),.11);bandPts.push([hv.x,hv.y,-.035]);}
   tube(head,bandPts,.03,M.cloth,C.dark,coarse?16:24);
   tube(head,bandPts.slice(4,9),.042,M.cloth,C.trim,8);
   [-1,1].forEach(function(s){oval(head,M.cloth,C.dark,s*.455,.36,-.01,.05,.125,.115);oval(head,M.cloth,C.cloth,s*.492,.36,-.01,.03,.092,.085);
    add(head,new T.TorusGeometry(.098,.024,coarse?5:7,coarse?14:20),M.cloth,mul(C.dark,1.6),s*.44,.36,-.01,1,1.1,1,0,PI/2,0);});
  }else if(style===8){
   // Schleife: zwei Flügel mit Falte, Knoten und Bänder.
   place(head,skull(.72,.72,.13),skullN(.72,.72),.35,function(g){g.scale.setScalar(1.45);g.updateMatrix();
    [-1,1].forEach(function(s){oval(g,M.cloth,function(px,py,pz,c){return c.copy(C.cloth).multiplyScalar(.72+.36*sm(s*px*.5+.5));},s*.07,0,0,.075,.058,.026,0,0,s*.2,small);
     oval(g,M.cloth,mul(C.cloth,.62),s*.045,0,.012,.03,.03,.018,0,0,0,tiny);
     strand(g,[V(s*.01,-.01,.005),V(s*.04,-.07,.004),V(s*.065,-.14,0)],[V(0,0,1),V(0,0,1),V(0,0,1)],.026,.01,{mat:M.cloth,col:mul(C.cloth,.86),flat:1,root:.7,tip:.75,rings:5,round:1});});
    oval(g,M.cloth,mul(C.cloth,.82),0,0,.016,.03,.034,.028,0,0,0,tiny);});
  }

  // ---------- Bündeln: je Material und Rigteil ein Mesh, nie über Gelenke oder Augen-Pivots hinweg ----------
  function batch(g){var buckets=new Map();g.children.slice().forEach(function(m){if(!m.isMesh)return;m.updateMatrix();var geo=m.geometry.index?m.geometry.toNonIndexed():m.geometry.clone();geo.applyMatrix4(m.matrix);
    var key=m.material.uuid;if(!buckets.has(key))buckets.set(key,{material:m.material,geometries:[],name:''});var b=buckets.get(key);if(!b.name&&m.name)b.name=m.name;b.geometries.push(geo);g.remove(m);m.geometry.dispose();});
   var result=[];buckets.forEach(function(b){var total=0;b.geometries.forEach(function(geo){total+=geo.attributes.position.count;});
    var pos=new Float32Array(total*3),norm=new Float32Array(total*3),colors=new Float32Array(total*3),uv=new Float32Array(total*2),o=0;
    b.geometries.forEach(function(geo){var a=geo.attributes;pos.set(a.position.array,o*3);norm.set(a.normal.array,o*3);colors.set(a.color.array,o*3);if(a.uv)uv.set(a.uv.array,o*2);o+=a.position.count;geo.dispose();});
    var geo=new T.BufferGeometry();geo.setAttribute('position',new T.BufferAttribute(pos,3));geo.setAttribute('normal',new T.BufferAttribute(norm,3));geo.setAttribute('uv',new T.BufferAttribute(uv,2));geo.setAttribute('color',new T.BufferAttribute(colors,3));geo.computeBoundingBox();geo.computeBoundingSphere();
    var m=new T.Mesh(geo,b.material);m.name=b.name||'merged';m.castShadow=true;m.receiveShadow=true;g.add(m);result.push(m);});return result;}
  rig.forEach(batch);var headMeshes=batch(head);batch(root);
  root.userData={characterArt:true,cfg:cfg,headGroup:head,head:headMeshes.find(function(m){return m.material===M.skin;}),mouth:mouth,eyes:eyes,eyeOpen:1,
   hairMat:M.hair,hairBaseHex:hairHex,limbs:{ll:ll,rl:rl,la:la,ra:ra,lk:knees[0],rk:knees[1],lf:feet[0],rf:feet[1],le:elbows[0],re:elbows[1]},upper:upper,walk:0,blinkT:2.6,
   ageScale:1,ageScaleT:1,headScale:1,headScaleT:1,headStoop:0,headStoopT:0,headBase:.96,tallY:1.1,slimX:.96};
  head.scale.setScalar(.96);root.scale.set(.96,1.1,.96);
  return root;
 };
})(typeof window!=='undefined'?window:globalThis);
