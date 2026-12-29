/* Prisma Rallye · Kampagne: das echte Bild. Legt sich über den Baukasten (werk.js) und ersetzt dort das Comiclicht:
   Schatten der Sonne, Glanz aus dem Himmel, nasse Fahrbahn mit Spiegelung, Oberflächen aus Fotos, Filmfarben, keine Tuschelinien.
   Der Comiclook bleibt wählbar (Einstellungen, Bildstil) und benutzt nichts aus dieser Datei. */
(function (root) {
  "use strict";
  var M = Math, ORT = "/assets/prisma-rallye/echt/", werk = root.RallyeWerk;
  function tausche(s, a, b) { var i = s.indexOf(a); if (i < 0) { if (root.console) root.console.warn("Prisma Rallye, Bildstil: Stelle fehlt", a.slice(0, 50)); return s; } return s.slice(0, i) + b + s.slice(i + a.length); }
  root.RallyeWerk = function (T, wahl) {
    var W = werk(T); if (!wahl || !wahl.echt) return W;
    var U = W.U, KOPF = W.KOPF, LICHT = W.LICHT, stoff = W.stoff, kontur = W.kontur, himmel = W.himmel, leer = new T.DataTexture(new Uint8Array([255, 255, 255, 255]), 1, 1, T.RGBAFormat); leer.needsUpdate = true;
    W.echt = true;
    function bild(n) { var t = new T.TextureLoader().load(ORT + n + ".webp"); t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = 8; return t; }
    var HOLE = "uniform sampler2D hb;uniform vec4 hbo;uniform float hbf;vec4 hol(vec2 p){vec2 q=(p-hbo.xy)/hbf;if(q.x<0.||q.y<0.||q.x>hbo.z-1.||q.y>hbo.w-1.)return vec4(-40.,-9.,0.,0.);vec2 i=floor(q),f=q-i;vec4 a=texture2D(hb,(i+vec2(.5))/hbo.zw),b=texture2D(hb,(i+vec2(1.5,.5))/hbo.zw),c=texture2D(hb,(i+vec2(.5,1.5))/hbo.zw),d=texture2D(hb,(i+vec2(1.5))/hbo.zw);return f.x+f.y<1.?a+(b-a)*f.x+(c-a)*f.y:d+(c-d)*(1.-f.x)+(b-d)*(1.-f.y);}",
      /* Lichtnetz am Grund: die Sonne bündelt sich in den Wellen */
      NETZ = "float netz(vec2 p){vec2 q=p*.62+vec2(n2(p*.5+t*.25),n2(p*.5-t*.22+7.))*1.3;float a=abs(n2(q+t*.18)-.5),b=abs(n2(q*1.31-t*.21+4.)-.5);return pow(clamp(1.-min(a,b)*5.5,0.,1.),3.);}";
    var umg = new T.WebGLCubeRenderTarget(128, { generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter });
    Object.assign(U, { sm: { value: leer }, smM: { value: new T.Matrix4() }, smA: { value: 0 }, umg: { value: umg.texture } });
    var BILD = { asD: { value: bild("asphalt") }, asN: { value: bild("asphalt-n") }, boD: { value: bild("boden") }, feD: { value: bild("fels") } }, SPIEGEL = { spB: { value: leer }, spM: { value: new T.Matrix4() }, spY: { value: 0 }, spA: { value: 0 } };

    /* ---------- Licht ---------- */
    var KOPF2 = KOPF + "uniform sampler2D sm;uniform mat4 smM;uniform float smA;uniform samplerCube umg;";
    var LICHT2 = "\n#ifndef GLANZ\n#define GLANZ .12\n#endif\n" +
      "float smT(vec2 p,float z){vec4 q=texture2D(sm,p);return step(z,dot(q,vec4(1.,1./255.,1./65025.,1./16581375.)));}" +
      "float schatten(vec3 p,vec3 n){if(smA<.5)return 1.;vec4 q=smM*vec4(p+n*.09,1.);vec3 c=q.xyz*.5+.5;vec2 e=abs(q.xy);float r=max(e.x,e.y);if(r>1.||c.z>1.)return 1.;c.z-=.0011;float a=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453)*6.283,s=0.,w=.00085;for(int i=0;i<8;i++){float k=float(i),l=sqrt((k+.5)/8.)*w;vec2 o=vec2(cos(a+k*2.4),sin(a+k*2.4))*l;s+=smT(c.xy+o,c.z);}return mix(s/8.,1.,smoothstep(.8,1.,r));}" +
      "vec3 umwelt(vec3 r,float g){return textureCube(umg,vec3(r.x,max(r.y,-.12),r.z),(1.-g)*5.5).rgb;}" +
      "vec3 licht(vec3 f,vec3 n,float l,float rs){vec3 v=normalize(cameraPosition-vP),hv=normalize(v+richtung);float d=dot(n,richtung),g=GLANZ*smoothstep(.10,.34,max(f.r,max(f.g,f.b))),k=max(0.,d);float sh=d>0.?schatten(vP,n):0.;" +
      "vec3 am=mix(unten,oben,n.y*.5+.5)*.90,c=f*(am+sonne*k*sh*1.42+sonne*.10);" +
      "float fr=pow(1.-max(0.,dot(n,v)),5.),po=mix(10.,420.,g*g);c+=sonne*pow(max(0.,dot(n,hv)),po)*sh*mix(.05,1.5,g*g);" +
      "vec3 re=umwelt(reflect(-v,n),g);c=mix(c,re,clamp((.045+.75*fr)*g*(.55+.45*sh),0.,.8));c+=rand*fr*rs*.16*(1.-g);" +
      /* Blätter gegen die Sonne leuchten von innen */
      "c+=f*sonne*pow(max(0.,dot(-v,richtung)),3.)*smoothstep(.03,.16,f.g-max(f.r*.92,f.b))*(.25+.75*schatten(vP,-n))*1.1;" +
      "return mix(c,f*(1.35+.35*puls),clamp(l,0.,1.));}" + LICHT.slice(LICHT.indexOf("vec3 dunst("));
    W.KOPF = KOPF2; W.LICHT = LICHT2;
    /* Gras und Blätter lassen Licht durch, darum bleibt dort der Glanz klein. o.glanz: 0 matt, 1 Klarlack */
    W.stoff = function (o) { o = Object.assign({}, o, { tusche: 0 }); var m = stoff(o); m.fragmentShader = tausche(tausche(m.fragmentShader, KOPF, KOPF2), LICHT, LICHT2); if (o.glanz !== undefined) m.defines.GLANZ = o.glanz.toFixed(2); return m; };
    W.kontur = function (a, b, c) { var m = kontur(a, b, c); m.visible = false; return m; };

    /* ---------- Fahrbahn und Gelände ---------- */
    var NASS = { 1: 0.34, 2: 1, 3: 0.75, 4: 0.12, 5: 0.5, 6: 0.8 }, GRAU = { 1: 0.65, 2: 0.45, 3: 0.35, 4: 0, 5: 0.35, 6: 0 };
    W.strasse = function (m, nr) {
      Object.assign(m.uniforms, BILD, SPIEGEL); m.uniforms.nass.value = NASS[nr]; m.userData = { strasse: 1 };
      m.fragmentShader = tausche(m.fragmentShader, "uniform float lang,nass;", "uniform float lang,nass,spY,spA;uniform sampler2D asD,asN,spB;uniform mat4 spM;");
      m.fragmentShader = tausche(m.fragmentShader, "vec3 v=normalize(cameraPosition-vP);float gl=pow(1.-max(0.,v.y),4.)*nass;c=licht(c,n,l,0.);c=mix(c,mix(nebel,rand,.4),gl*(aq<b?1.:.4));",
        "vec3 v=normalize(cameraPosition-vP);float we=distance(cameraPosition,vP),na=smoothstep(70.,8.,we),bahn=aq<b?1.:0.;" +
        "float tl=dot(mix(texture2D(asD,vP.xz*.31).rgb,texture2D(asD,vP.zx*.047+.3).rgb,.35+.4*(1.-na)),vec3(.33))/.36;vec3 tn=texture2D(asN,vP.xz*.31).xyz*2.-1.;" +
        "c=mix(c,vec3(dot(c,vec3(.3,.59,.11))),bahn*" + GRAU[nr].toFixed(2) + "*(1.-l));c*=mix(1.,mix(.45,1.32,clamp(tl*.62,0.,1.3)),mix(.55,.9,bahn));" +
        "float pf=smoothstep(.50,.66,fb(vP.xz*.13+2.7))*bahn,fe=nass*(bahn*.42+pf*.58);vec3 nn=normalize(n+vec3(tn.x,0.,-tn.y)*na*.55*(1.-pf*.95));" +
        "c*=1.-fe*.42*(1.-l);c=licht(c,nn,l,0.);" +
        "float fr=mix(" + (nr === 2 || nr === 6 ? ".24" : nr === 3 ? ".16" : ".07") + ",1.,pow(1.-max(0.,dot(nn,v)),4.2));vec3 rn=normalize(mix(nn,n,.65)),spg=umwelt(reflect(-v,rn),mix(.45,.95,pf));" +
        "float da=spA*smoothstep(1.5,.35,abs(vP.y-spY));if(da>.01){vec4 pc=spM*vec4(vP,1.);vec2 p=pc.xy/pc.w+(nn.xz-n.xz)*.10;float br=mix(.020,.003,pf);vec3 sum=vec3(0.);for(int i=0;i<6;i++){float k=float(i)-2.5;sum+=texture2D(spB,p+vec2(sin(k*7.)*.18,k*.5)*br).rgb;}spg=mix(spg,sum/6.,da);}" +
        "c=mix(c,spg,clamp(fr*fe*1.25,0.,.9));");
      return m;
    };
    W.gelaende = function (m, nr) {
      Object.assign(m.uniforms, BILD); m.fragmentShader = tausche(m.fragmentShader, "uniform vec3 b1,b2,b3;", "uniform vec3 b1,b2,b3;uniform sampler2D boD,feD;");
      m.fragmentShader = tausche(m.fragmentShader, "c=licht(c,n,l,.12);", "float fels=smoothstep(.86,.62,n.y),w0=smoothstep(160.,25.,distance(cameraPosition,vP));float bt=dot(mix(texture2D(boD,vP.xz*.028+.4).rgb,texture2D(boD,vP.xz*.17).rgb,.55*w0),vec3(.33))/.36,ft=dot(mix(texture2D(feD,vP.xy*.07).rgb,texture2D(feD,vP.zy*.07).rgb,step(.5,abs(n.x)/(abs(n.x)+abs(n.z)+.001))),vec3(.33))/.40;" +
        "float fl=fb(vP.xz*.045+3.),hu=fb(vP.xz*.9);" + (nr === 1 || nr === 4 ? "float gn=smoothstep(.0,.18,c.g-c.r)*(1.-fels);c=mix(c,c*mix(vec3(.62,.80,.46),vec3(1.12,.98,.66),fl)*(.72+.5*hu),gn*" + (nr === 1 ? ".95" : ".5") + ");" : "") + "c*=mix(1.,pow(max(mix(bt,ft,fels),0.),1.5)," + (nr === 5 ? ".35" : nr === 2 ? ".3" : ".72") + ");n=normalize(n+vec3(bt-1.,0.,ft-1.)*.22*w0);c=licht(c,n,l,.12);");
      return m;
    };
    /* ---------- Himmel: Wolken mit Licht- und Schattenseite ---------- */
    W.himmel = function (nr) {
      var o = himmel(nr), f = o.material.fragmentShader, a = f.indexOf("void wolken("), b = f.indexOf("void umriss(");
      o.material.fragmentShader = f.slice(0, a) + "float f5(vec2 p){float s=0.,a=.5;mat2 r=mat2(.8,.6,-.6,.8);for(int i=0;i<5;i++){s+=a*n2(p);p=r*p*2.07+3.7;a*=.5;}return s;}" +
        "void wolken(inout vec3 c,vec3 d,float h,vec3 a,vec3 b,float gr,float dz){if(h<.012)return;vec2 q=d.xz/(h+.16)*1.25*dz+t*.006;q+=.35*vec2(n2(q*1.3+9.),n2(q*1.3));float w=f5(q),k=f5(q+normalize(richtung.xz)*.16),g2=gr-.03;float al=smoothstep(g2,g2+.20,w)*smoothstep(.012,.13,h),di=smoothstep(g2+.05,g2+.42,w),li=clamp(.62+(w-k)*3.2-di*.35,0.,1.);float so=max(0.,dot(d,richtung));vec3 wo=mix(b*vec3(.62,.66,.78),a*1.05,li);wo+=vec3(1.,.78,.5)*pow(so,14.)*(1.-di)*.55;wo=mix(wo,nebel,smoothstep(.22,.02,h)*.5);c=mix(c,wo,al*.95);}" + f.slice(b);
      return o;
    };
    /* ---------- Wasser: Wellen aus zwei Rauschlagen, Himmel spiegelt sich, Sonne glitzert ---------- */
    var wasser = W.wasser; W.wasser = function (nr) {
      var m = wasser(nr); m.uniforms.umg = U.umg; m.uniforms.sonne = U.sonne; m.userData = { wasser: 1 }; Object.assign(m.uniforms, { hb: { value: leer }, hbo: { value: new T.Vector4() }, hbf: { value: 1 }, tiefW: { value: 0 } });
      m.fragmentShader = "uniform float t;uniform vec3 nebel,a,b,s,richtung,sonne;uniform vec2 nebelz;uniform samplerCube umg;uniform float tiefW;varying vec3 vP;" + W.RAUSCH + HOLE + NETZ + "float wh(vec2 p){return n2(p*.16+t*.22)*.9+n2(p*.43-vec2(t*.5,t*.31))*.42+n2(p*1.15+vec2(t*.8,-t*.6))*.17;}" +
        "void main(){vec3 v=normalize(cameraPosition-vP);float we=distance(cameraPosition,vP);vec2 p=vP.xz;float e=.22,h0=wh(p),fl=1./(1.+we*.018);vec3 n=normalize(vec3((h0-wh(p+vec2(e,0.)))*1.15*fl,e*1.6,(h0-wh(p+vec2(0.,e)))*1.15*fl));" +
        "float fr=.03+.97*pow(1.-max(0.,dot(n,v)),5.);vec3 c=mix(b*.55,a*.62,smoothstep(.55,1.15,h0)*.6+.25*n.y*v.y);vec3 r=reflect(-v,n);r.y=abs(r.y)+.10;c=mix(c,textureCube(umg,normalize(r),1.).rgb*.92,clamp(fr*.62,0.,.6));" +
        "\n#ifdef UFER\nvec4 hq=hol(vP.xz);float ti=max(0.,tiefW-hq.x);if(hq.w>.5&&ti<7.){vec2 un=vP.xz-v.xz/max(.25,v.y)*min(ti,2.)*.55+n.xz*.35;float se=exp(-ti*.62)*(1.-fr*.8);vec3 gr=vec3(.90,.78,.56)*mix(vec3(1.),vec3(.45,.92,.95),1.-exp(-ti*.55));gr*=.62+.5*sonne;gr+=sonne*netz(un)*exp(-ti*.45)*smoothstep(.05,.5,ti)*smoothstep(110.,15.,we)*1.1;c=mix(c,gr,se);float sm=ti+.22*sin(t*.9+vP.x*.11)+.35*(n2(p*.55+t*.1)-.5);c=mix(c,s,(smoothstep(.34,.04,sm)*(.45+.55*n2(p*2.3+t*.15))+.45*smoothstep(.10,.0,abs(sm-.75-.2*sin(t*.6)))*n2(p*1.7))*smoothstep(150.,40.,we));}\n#endif\n" + "c+=sonne*pow(max(0.,dot(normalize(v+richtung),n)),260.)*2.2;c=mix(c,s,smoothstep(1.14,1.30,h0)*.45*fl);c=mix(c,nebel,smoothstep(nebelz.x,nebelz.y*2.4,we)*.85);gl_FragColor=vec4(c,1.);}";
      return m;
    };

    /* ---------- Höhenbild des Geländes: Höhe, Abstand zur Fahrbahn, Steilheit. Daraus wachsen Wiese und flaches Ufer ---------- */
    var wiese = null;
    W.boden = function (A, g, h) {
      if (!W.ren.capabilities.isWebGL2) return; var n = h.n, m = h.m, D = new Float32Array(n * m * 4), i, no = h.geo.attributes.normal.array; for (i = 0; i < n * m; i++) { D[i * 4] = h.HO[i]; D[i * 4 + 1] = h.AD[i]; D[i * 4 + 2] = no[i * 3 + 1]; D[i * 4 + 3] = 1; }
      var tx = new T.DataTexture(D, n, m, T.RGBAFormat, T.FloatType); tx.needsUpdate = true; h.geo.addEventListener("dispose", function () { tx.dispose(); }); var u = { hb: { value: tx }, hbo: { value: new T.Vector4(h.X0, h.Z0, n, m) }, hbf: { value: h.FEIN } };
      if (h.wasser && h.wasser.uniforms.hb && h.nr === 1) { Object.assign(h.wasser.uniforms, u); h.wasser.uniforms.tiefW = { value: h.hoehe }; h.wasser.defines.UFER = 1; }
      wiese = null; if (h.nr !== 1 && h.nr !== 4) return;
      /* Halm: fünf Punkte, nach oben schmal, gebogen. Das Feld läuft mit der Kamera mit und schliesst an sich selbst an */
      var MAX = 110000, geo = new T.InstancedBufferGeometry(), R = new Float32Array(MAX * 4), z = 7; function r() { z = (z * 16807) % 2147483647; return z / 2147483647; } for (i = 0; i < MAX * 4; i++) R[i] = r();
      geo.setAttribute("position", new T.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, -0.72, 0.5, 0, 0.72, 0.5, 0, 0, 1, 0], 3)); geo.setIndex([0, 1, 2, 2, 1, 3, 2, 3, 4]); geo.setAttribute("wo", new T.InstancedBufferAttribute(R, 4)); geo.instanceCount = 0;
      var mat = new T.ShaderMaterial({ side: T.DoubleSide, uniforms: Object.assign({ b1: { value: h.farbe[0] }, b2: { value: h.farbe[1] }, mitte: { value: new T.Vector2() }, feld: { value: 90 } }, u, U),
        vertexShader: "attribute vec4 wo;uniform vec2 mitte;uniform float feld,t;varying vec3 vN,vP,vG;varying float vH;" + W.RAUSCH + HOLE +
          "void main(){vec2 p=wo.xy*feld;p+=feld*floor((mitte-p)/feld+.5);vec4 q=hol(p);vec2 e=abs(p-mitte)/feld*2.;float rand=1.-smoothstep(.72,1.,max(e.x,e.y)),fl=fb(p*.07+5.);" +
          (h.nr === 1 ? "float gr=smoothstep(1.2,4.5,q.x+fb(p*.12)*4.-1.5);float da=smoothstep(.45,.75,gr);" : "float da=smoothstep(.40,.62,fb(p*.045+2.));") +
          "da*=smoothstep(.55,1.5,q.y+wo.z*.7)*smoothstep(.76,.86,q.z)*q.w*rand*step(wo.w*.70,.38+fl);float we=distance(cameraPosition.xz,p),ho=(.26+.42*wo.z)*(.55+.9*fl)*da,br=(.017+.009*wo.w)*(1.+we*.055);" +
          "float w=wo.w*40.,k=position.y;vec2 s=vec2(cos(w),sin(w)),bi=vec2(sin(w*1.7),cos(w*2.3))*.32;float wi=n2(p*.11+vec2(t*.9,t*.35))-.35;bi+=vec2(.75,.4)*wi*.8+vec2(.06*sin(t*3.1+w));" +
          "vec3 a=vec3(p.x,q.x-.05,p.y);a.xz+=s*position.x*br+bi*ho*k*k;a.y+=ho*k*(1.-.22*dot(bi,bi)*k);vP=da<.02?vec3(0.):a;vN=normalize(vec3(bi.x*.5-s.y*.35,1.,bi.y*.5+s.x*.35));vH=k;vG=vec3(fl,wo.z,wo.w);gl_Position=da<.02?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(a,1.);}",
        fragmentShader: KOPF2.replace("varying vec3 vF,vN,vP;varying float vL;", "varying vec3 vN,vP,vG;varying float vH;uniform vec3 b1,b2;") + LICHT2 + (h.nr === 1 ?
          "vec3 gruen(){vec3 c=mix(vec3(.17,.30,.11),vec3(.36,.47,.15),vG.x);return mix(c,vec3(.66,.58,.30),step(.86,vG.y)*.75);}" : "vec3 gruen(){return mix(b1*.72,b2*.95,vG.x)*vec3(.86,1.02,.80);}") +
          "void main(){vec3 c=gruen()*mix(.62,1.30,vH);c=licht(c,normalize(vN),0.,0.);gl_FragColor=vec4(dunst(c,0.),1.);}" });
      mat.userData = { wiese: 1 }; wiese = new T.Mesh(geo, mat); wiese.frustumCulled = false; g.add(wiese);
    };
    function wieseVor(kam, stufe) { if (!wiese) return; var u = wiese.material.uniforms, f = stufe > 1 ? 72 : 42; wiese.geometry.instanceCount = stufe > 1 ? 110000 : stufe > 0 ? 16000 : 0; wiese.visible = stufe > 0; u.feld.value = f; kam.getWorldDirection(vA); vB.setFromMatrixPosition(kam.matrixWorld); var l = M.hypot(vA.x, vA.z) || 1; u.mitte.value.set(vB.x + vA.x / l * f * 0.42, vB.z + vA.z / l * f * 0.42); }

    /* ---------- Vorbereitung je Strecke und je Bild ---------- */
    var tiefe = new T.ShaderMaterial({ side: T.DoubleSide, vertexShader: "varying float z;void main(){vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\np=instanceMatrix*p;\n#endif\ngl_Position=projectionMatrix*modelViewMatrix*p;z=gl_Position.z*.5+.5;}", fragmentShader: "varying float z;void main(){vec4 e=fract(min(z,.99999)*vec4(1.,255.,65025.,16581375.));e-=e.yzww*vec4(1./255.,1./255.,1./255.,0.);gl_FragColor=e;}" });
    var sonne = new T.OrthographicCamera(-1, 1, 1, -1, 1, 420), smz = null, spz = null, spk = new T.PerspectiveCamera(), gross = [], strasse = null, wegS = [], HALB = 62, vA = new T.Vector3(), vB = new T.Vector3(), vC = new T.Vector3(), eb = new T.Plane(), cl = new T.Vector4(), qv = new T.Vector4(), schwarz = new T.Color(), alt = new T.Color();
    sonne.layers.set(3);
    function ziel(n, h, o) { return new T.WebGLRenderTarget(n, h, Object.assign({ generateMipmaps: false, stencilBuffer: false }, o)); }
    /* nach dem Bauen der Welt: Himmel für die Spiegelungen einfangen, Schattenwerfer merken */
    W.fertig = function (ren, scene, h) {
      var s = new T.Scene(), w = new T.CubeCamera(0.1, 10, umg), z = ren.getRenderTarget(); s.add(new T.Mesh(h.geometry, h.material)); s.children[0].frustumCulled = false; w.update(ren, s); ren.setRenderTarget(z);
      strasse = null; wegS = []; gross = []; scene.updateMatrixWorld(true); scene.traverse(function (o) { if (!o.isMesh || !o.material) return; if (o.isInstancedMesh) gross.push([o, null]); else if (o.geometry.index && o.geometry.index.count > 6000) { if (!o.geometry.boundingSphere) o.geometry.computeBoundingSphere(); if (o.geometry.boundingSphere.radius < 260) gross.push([o, o.geometry.boundingSphere]); } var m = o.material, u = m.userData || {}; if (u.strasse) strasse = o; if (u.wasser || u.wiese) wegS.push(o); if (m.transparent || m.depthWrite === false || !m.visible || u.strasse || u.wasser || u.wiese || !m.isShaderMaterial) return; o.layers.enable(3); });
    };
    W.vor = function (ren, scene, kam, mitte, stufe, breite, hoehe) {
      wieseVor(kam, stufe);
      if (!mitte) { U.smA.value = SPIEGEL.spA.value = 0; return; } var an = stufe > 0, z = ren.getRenderTarget(), auto = ren.autoClear; ren.getClearColor(alt); var alA = ren.getClearAlpha();
      U.smA.value = an ? 1 : 0;
      if (an) {
        HALB = stufe > 1 ? 62 : 40; var g = stufe > 1 ? 2048 : 1024; if (!smz || smz.width !== g) { if (smz) smz.dispose(); smz = ziel(g, g, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }); U.sm.value = smz.texture; }
        kam.getWorldDirection(vA); vA.y = 0; vA.normalize().multiplyScalar(HALB * 0.62).add(mitte); sonne.left = sonne.bottom = -HALB; sonne.right = sonne.top = HALB; sonne.updateProjectionMatrix();
        sonne.position.copy(U.richtung.value).multiplyScalar(200).add(vA); sonne.up.set(0, 1, 0); sonne.lookAt(vA); sonne.updateMatrixWorld(true);
        /* auf ganze Bildpunkte einrasten, sonst flimmern die Kanten */
        vB.set(0, 0, 0).applyMatrix4(sonne.matrixWorldInverse.copy(sonne.matrixWorld).invert()); var px = HALB * 2 / g; vC.setFromMatrixColumn(sonne.matrixWorld, 0); sonne.position.addScaledVector(vC, -(M.round(vB.x / px) * px - vB.x)); vC.setFromMatrixColumn(sonne.matrixWorld, 1); sonne.position.addScaledVector(vC, -(M.round(vB.y / px) * px - vB.y)); sonne.updateMatrixWorld(true); sonne.matrixWorldInverse.copy(sonne.matrixWorld).invert();
        U.sm.value = leer; scene.overrideMaterial = tiefe; ren.setRenderTarget(smz); ren.setClearColor("#ffffff", 1); ren.clear(); ren.autoClear = false; ren.render(scene, sonne); ren.autoClear = auto; scene.overrideMaterial = null; U.sm.value = smz.texture; U.smM.value.multiplyMatrices(sonne.projectionMatrix, sonne.matrixWorldInverse);
      }
      /* Spiegelbild der Welt an der Höhe der Fahrbahn unter dem eigenen Kart */
      var nass = strasse && stufe > 1 && strasse.material.uniforms.nass.value > 0.2; SPIEGEL.spA.value = nass ? 1 : 0;
      if (nass) {
        var bw = M.max(64, breite >> 1), bh = M.max(64, hoehe >> 1); if (!spz || spz.width !== bw || spz.height !== bh) { if (spz) spz.dispose(); spz = ziel(bw, bh, { minFilter: T.LinearFilter, magFilter: T.LinearFilter }); }
        var y = mitte.y; SPIEGEL.spY.value = y; vA.setFromMatrixPosition(kam.matrixWorld); kam.getWorldDirection(vB).add(vA); vC.copy(kam.up); spk.position.set(vA.x, 2 * y - vA.y, vA.z); spk.up.set(vC.x, -vC.y, vC.z); vB.y = 2 * y - vB.y; spk.lookAt(vB); spk.updateMatrixWorld(true); spk.matrixWorldInverse.copy(spk.matrixWorld).invert(); spk.projectionMatrix.copy(kam.projectionMatrix);
        SPIEGEL.spM.value.set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1).multiply(spk.projectionMatrix).multiply(spk.matrixWorldInverse);
        /* nahe Schnittebene auf die Fahrbahn legen: was darunter liegt, spiegelt sich nicht */
        eb.setFromNormalAndCoplanarPoint(vC.set(0, 1, 0), vA.set(0, y + 0.02, 0)).applyMatrix4(spk.matrixWorldInverse); cl.set(eb.normal.x, eb.normal.y, eb.normal.z, eb.constant); var p = spk.projectionMatrix.elements; qv.set((M.sign(cl.x) + p[8]) / p[0], (M.sign(cl.y) + p[9]) / p[5], -1, (1 + p[10]) / p[14]); cl.multiplyScalar(2 / cl.dot(qv)); p[2] = cl.x; p[6] = cl.y; p[10] = cl.z + 1; p[14] = cl.w; spk.projectionMatrixInverse.copy(spk.projectionMatrix).invert();
        SPIEGEL.spB.value = leer; strasse.visible = false; wegS.forEach(function (o) { o.visible = false; }); /* Zuschauer und ferne Abschnitte spiegeln sich nicht: spart rund die Hälfte der Dreiecke */
        var zu = gross.filter(function (q) { if (!q[0].visible || q[0].parent !== strasse.parent) return false; if (q[1] && vA.copy(q[1].center).applyMatrix4(q[0].matrixWorld).distanceTo(kam.position) - q[1].radius < 45) return false; q[0].visible = false; return true; }); ren.setRenderTarget(spz); ren.setClearColor(U.nebel.value, 1); ren.clear(); ren.render(scene, spk); zu.forEach(function (q) { q[0].visible = true; }); strasse.visible = true; wegS.forEach(function (o) { o.visible = true; }); SPIEGEL.spB.value = spz.texture;
      }
      ren.setRenderTarget(z); ren.setClearColor(alt, alA);
    };
    /* ---------- Nachbearbeitung: rechnet über den Weisspunkt hinaus, Leuchten, Filmkurve, Körnung ---------- */
    W.glanz = function () {
      var G = { stufe: 1, u: null }, W_ = 0, H_ = 0, haupt, klein = [], cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1), sz = new T.Scene(), quad = new T.Mesh(new T.PlaneGeometry(2, 2)), ren = W.ren; quad.frustumCulled = false; sz.add(quad);
      var weit = ren.capabilities.isWebGL2 && ren.extensions.get("EXT_color_buffer_float") ? T.HalfFloatType : T.UnsignedByteType;
      var TIEF = "uniform highp sampler2D tz;uniform vec4 pj;float zt(vec2 q){return pj.w/(texture2D(tz,q).r*2.-1.+pj.z);}vec3 ort(vec2 q){float z=zt(q);return vec3((q*2.-1.)*z/pj.xy,-z);}";
      function st(f, u) { return new T.ShaderMaterial({ uniforms: u, vertexShader: "varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}", fragmentShader: f, depthTest: false, depthWrite: false }); }
      var hell = st("uniform sampler2D b;uniform vec2 p;varying vec2 v;vec3 g(vec2 o){return min(texture2D(b,v+p*o).rgb,vec3(2.4));}void main(){vec3 c=(g(vec2(-1.,-1.))+g(vec2(1.,-1.))+g(vec2(-1.,1.))+g(vec2(1.,1.)))*.25;float m=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.95,1.5,m),1.);}", { b: { value: null }, p: { value: new T.Vector2() } });
      var ab = st("uniform sampler2D b;uniform vec2 p;varying vec2 v;void main(){vec3 c=texture2D(b,v).rgb*.2;for(int i=0;i<8;i++){float a=float(i)*.7854;c+=texture2D(b,v+p*1.7*vec2(cos(a),sin(a))).rgb*.1;}gl_FragColor=vec4(c,1.);}", { b: { value: null }, p: { value: new T.Vector2() } });
      /* Fugen und Berührungsstellen werden dunkel: zwölf Proben im Umkreis aus dem Tiefenbild */
      var fuge = st(TIEF + "uniform vec2 p;varying vec2 v;void main(){vec2 v0=(floor(v/p)+.5)*p;vec3 o=ort(v0);if(-o.z>95.){gl_FragColor=vec4(1.);return;}vec3 dx=ort(v0+vec2(p.x,0.))-o,dx2=o-ort(v0-vec2(p.x,0.)),dy=ort(v0+vec2(0.,p.y))-o,dy2=o-ort(v0-vec2(0.,p.y));dx=abs(dx.z)<abs(dx2.z)?dx:dx2;dy=abs(dy.z)<abs(dy2.z)?dy:dy2;vec3 n=normalize(cross(dx,dy));float r=.85,a=fract(52.9829*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))))*6.283,s=0.;vec2 k=min(vec2(.09),r*pj.xy*.5/-o.z);for(int i=0;i<12;i++){float f=float(i),w=a+f*2.4;vec3 d=ort(v0+vec2(cos(w),sin(w))*k*sqrt((f+.6)/12.))-o;float l=dot(d,d);s+=max(0.,dot(d,n)-.05-.004*-o.z)/(l+.05)*smoothstep(r*r*2.2,0.,l);}gl_FragColor=vec4(vec3(clamp(1.-s*.125,.22,1.)),1.);}", { tz: { value: null }, pj: { value: new T.Vector4() }, p: { value: new T.Vector2() } });
      /* Sonnenstrahlen: von jedem Bildpunkt zur Sonne laufen und zählen, wie viel Himmel dazwischen frei ist */
      var strahl = st("uniform highp sampler2D tz;uniform vec2 so;uniform float ver;varying vec2 v;void main(){vec2 d=(so-v)/22.*.92,q=v+d*fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);float s=0.,g=1.;for(int i=0;i<22;i++){vec2 e=(q-so)*vec2(ver,1.);s+=step(.99999,texture2D(tz,q).r)*g*exp(-dot(e,e)*7.);g*=.965;q+=d;}gl_FragColor=vec4(vec3(s/15.),1.);}", { tz: { value: null }, so: { value: new T.Vector2() }, ver: { value: 1.78 } });
      var ende = st("uniform sampler2D b,k1,k2,k3,fu,sr;uniform vec2 fp;uniform vec3 sf;uniform float kraft,riss,ecke,satt,t;uniform vec3 ton;varying vec2 v;vec3 film(vec3 x){x=pow(max(x,0.),vec3(2.2))*1.18;x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);return pow(clamp(x,0.,1.),vec3(1./2.2));}void main(){vec2 q=v-.5;float d=dot(q,q);vec3 c;if(riss>.002){vec2 o=q*riss*.024;c=vec3(texture2D(b,v+o).r,texture2D(b,v).g,texture2D(b,v-o).b);}else c=texture2D(b,v).rgb;float fg=(texture2D(fu,v+fp*vec2(-.75,-.75)).r+texture2D(fu,v+fp*vec2(.75,-.75)).r+texture2D(fu,v+fp*vec2(-.75,.75)).r+texture2D(fu,v+fp*vec2(.75,.75)).r)*.25;c*=mix(vec3(1.),mix(vec3(.10,.09,.16),vec3(1.),fg),1.-smoothstep(.9,1.6,max(c.r,max(c.g,c.b))));float srh=(texture2D(sr,v).r*2.+texture2D(sr,v+fp*3.).r+texture2D(sr,v-fp*3.).r)*.25;c+=sf*srh;c+=(texture2D(k1,v).rgb*.4+texture2D(k2,v).rgb*.45+texture2D(k3,v).rgb*.5)*kraft*.55;c=film(c);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,.94);c+=vec3(-.006,-.004,.012)*(1.-l)+vec3(.008,.002,-.004)*l;c*=1.-smoothstep(.16,.62,d)*ecke*.55;c+=(fract(sin(dot(v+fract(t),vec2(12.9898,78.233)))*43758.5453)-.5)*.018;gl_FragColor=vec4(c,1.);}", { b: { value: null }, k1: { value: leer }, k2: { value: leer }, k3: { value: leer }, fu: { value: leer }, sr: { value: leer }, fp: { value: new T.Vector2() }, sf: { value: new T.Vector3() }, kraft: { value: 0.6 }, riss: { value: 0 }, ecke: { value: 0.7 }, satt: { value: 1 }, ton: { value: new T.Color() }, t: U.t }); G.u = ende.uniforms;
      function z(w, h, m, t) { var o = { minFilter: T.LinearFilter, magFilter: T.LinearFilter, format: T.RGBAFormat, type: weit, depthBuffer: !!t, stencilBuffer: false, generateMipmaps: false }, r = m && ren.capabilities.isWebGL2 ? new T.WebGLMultisampleRenderTarget(w, h, o) : new T.WebGLRenderTarget(w, h, o); if (r.samples) r.samples = 4; return r; }
      var fz = null, sz2 = null, vS = new T.Vector3(), vK = new T.Vector3();
      G.weg = function () { if (haupt) haupt.dispose(); klein.forEach(function (k) { k.dispose(); }); haupt = null; klein = []; [fz, sz2].forEach(function (r) { if (r) r.dispose(); }); fz = sz2 = null; };
      G.groesse = function (w, h, s) { if (w === W_ && h === H_ && s === G.stufe && haupt) return; W_ = w; H_ = h; G.stufe = s; G.weg(); haupt = z(w, h, s > 1, true); if (s > 1 && ren.capabilities.isWebGL2) { haupt.depthTexture = new T.DepthTexture(w, h, T.UnsignedIntType); fz = z(M.max(8, w >> 1), M.max(8, h >> 1)); sz2 = z(M.max(8, w >> 2), M.max(8, h >> 2)); } for (var i = 0, q = 4; i < 3; i++, q *= 3) klein.push(z(M.max(8, w / q | 0), M.max(8, h / q | 0))); };
      function male(m, a) { quad.material = m; ren.setRenderTarget(a); ren.render(sz, cam); }
      G.male = function (scene, k) {
        ren.setRenderTarget(haupt); ren.clear(); ren.render(scene, k); hell.uniforms.b.value = haupt.texture; hell.uniforms.p.value.set(1 / W_, 1 / H_); male(hell, klein[0]);
        for (var i = 1; i < 3; i++) { ab.uniforms.b.value = klein[i - 1].texture; ab.uniforms.p.value.set(1 / klein[i - 1].width, 1 / klein[i - 1].height); male(ab, klein[i]); }
        var u = ende.uniforms; u.fu.value = u.sr.value = leer; u.sf.value.set(0, 0, 0);
        if (fz) {
          var e = k.projectionMatrix.elements, f = fuge.uniforms; f.tz.value = haupt.depthTexture; f.pj.value.set(e[0], e[5], e[10], e[14]); f.p.value.set(1 / W_, 1 / H_); f.pj.value.z = e[10]; male(fuge, fz); u.fu.value = fz.texture; u.fp.value.set(1 / fz.width, 1 / fz.height);
          var R = U.richtung.value; vK.setFromMatrixPosition(k.matrixWorld); vS.copy(R).multiplyScalar(500).add(vK).project(k); k.getWorldDirection(vK); var zu = vK.dot(R), an = zu > 0.05 && W.strahlen ? M.min(1, (zu - 0.05) * 3) * M.max(0, 1 - M.max(0, M.max(M.abs(vS.x), M.abs(vS.y)) - 1) / 0.9) : 0;
          if (an > 0.01) { strahl.uniforms.tz.value = haupt.depthTexture; strahl.uniforms.so.value.set(vS.x * 0.5 + 0.5, vS.y * 0.5 + 0.5); strahl.uniforms.ver.value = W_ / H_; male(strahl, sz2); u.sr.value = sz2.texture; var F = U.sonne.value; u.sf.value.set(F.r, F.g * 0.92, F.b * 0.8).multiplyScalar(an * W.strahlen); }
        }
        u.b.value = haupt.texture; u.k1.value = klein[0].texture; u.k2.value = klein[1].texture; u.k3.value = klein[2].texture; male(ende, null);
      };
      return G;
    };
    return W;
  };
})(window);
