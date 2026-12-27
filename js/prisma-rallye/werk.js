/* Prisma Rallye · Kampagne: Baukasten von Neon Jump für eine frei drehende Kamera, dazu schnelles Zusammenlegen vieler Formen,
   Himmelskuppel, Wasser und die Lichtstoffe (Schubfelder, Polbänder, Schilde). */
(function (root) {
  "use strict";
  var PLUS = "#ff5b6e", MINUS = "#2fd8ff";
  root.RallyePol = [PLUS, MINUS];
  root.RallyeWerk = function (T) {
    var W = root.JumpWerk(T), U = W.U, tiefe = "distance(cameraPosition,vP)";
    function frei(s) { return s.split("cameraPosition.z-vP.z").join(tiefe).split("cameraPosition.z-w.z").join("distance(cameraPosition,w.xyz)").split("vec2 d=w.xy-held[i].xy;float e=exp(-dot(d,d)*.8)*min(1.,biege*5.)*smoothstep(5.,2.5,abs(w.z));").join("vec2 d=w.xz-held[i].xz;float e=exp(-dot(d,d)*.25)*min(1.,biege*5.)*smoothstep(4.,1.,abs(w.y-held[i].y));"); }
    W.LICHT = frei(W.LICHT); W.VERT = frei(W.VERT); U.hinten = { value: 0 };
    var stoff = W.stoff, kontur = W.kontur;
    /* Innenlinie höchstens zwei Punkte breit, sonst frisst sie aus der Nähe die Farbe */
    W.stoff = function (o) { var m = stoff(o); m.fragmentShader = m.fragmentShader.replace("px=linie*tusche/max(4.,cameraPosition.z-vP.z)", "px=min(1.6*tusche,linie*tusche/max(4.,cameraPosition.z-vP.z))"); m.vertexShader = frei(m.vertexShader); m.fragmentShader = frei(m.fragmentShader); return m; };
    W.kontur = function (d, f, t) { var m = kontur(d, f, t === undefined ? 0.1 : t); m.vertexShader = frei(m.vertexShader); return m; };

    /* viele fertige Formen (mit Attribut farbe) zu einer einzigen zusammenlegen: [[geo, mat4, ton?], ...] */
    W.viele = function (l) {
      var n = 0, m = 0, x, y; l.forEach(function (q) { n += q[0].attributes.position.count; m += q[0].index ? q[0].index.count : q[0].attributes.position.count; });
      var P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), G = new Float32Array(n), B = new Float32Array(n), I = n > 65535 ? new Uint32Array(m) : new Uint16Array(m), a = 0, i = 0, wiegt = false;
      l.forEach(function (q) {
        var g = q[0], e = q[1].elements, p = g.attributes.position.array, o = g.attributes.normal.array, f = g.attributes.farbe.array, h = g.attributes.leucht.array, w = g.attributes.biege && g.attributes.biege.array, k = p.length / 3, j, t = q[2], ix = g.index && g.index.array, l3 = Math.hypot(e[0], e[1], e[2]) || 1;
        for (j = 0; j < k; j++) { x = j * 3; y = (a + j) * 3; var px = p[x], py = p[x + 1], pz = p[x + 2], nx = o[x], ny = o[x + 1], nz = o[x + 2]; P[y] = e[0] * px + e[4] * py + e[8] * pz + e[12]; P[y + 1] = e[1] * px + e[5] * py + e[9] * pz + e[13]; P[y + 2] = e[2] * px + e[6] * py + e[10] * pz + e[14]; N[y] = (e[0] * nx + e[4] * ny + e[8] * nz) / l3; N[y + 1] = (e[1] * nx + e[5] * ny + e[9] * nz) / l3; N[y + 2] = (e[2] * nx + e[6] * ny + e[10] * nz) / l3; C[y] = f[x] * (t ? t[0] : 1); C[y + 1] = f[x + 1] * (t ? t[1] : 1); C[y + 2] = f[x + 2] * (t ? t[2] : 1); G[a + j] = h[j]; if (w && w[j]) { B[a + j] = w[j] * l3; wiegt = true; } }
        if (ix) for (j = 0; j < ix.length; j++) I[i++] = ix[j] + a; else for (j = 0; j < k; j++) I[i++] = a + j; a += k;
      });
      var g = new T.BufferGeometry(); g.setAttribute("position", new T.BufferAttribute(P, 3)); g.setAttribute("normal", new T.BufferAttribute(N, 3)); g.setAttribute("farbe", new T.BufferAttribute(C, 3)); g.setAttribute("leucht", new T.BufferAttribute(G, 1)); if (wiegt) g.setAttribute("biege", new T.BufferAttribute(B, 1)); g.setIndex(new T.BufferAttribute(I, 1)); return g;
    };
    /* Lichtstoff: f setzt c (vec4) aus v (uv), t und farbe */
    W.licht = function (farbe, f, o) {
      o = o || {}; return new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: o.normal ? T.NormalBlending : T.AdditiveBlending, side: o.seite || T.DoubleSide, polygonOffset: !!o.boden, polygonOffsetFactor: -2, polygonOffsetUnits: -2, uniforms: Object.assign({ t: U.t, nebel: U.nebel, nebelz: U.nebelz, farbe: { value: new T.Color(farbe) }, a: { value: 1 } }, o.u || {}),
        vertexShader: "varying vec2 v;varying vec3 vP,vN;void main(){v=uv;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*viewMatrix*w;}",
        fragmentShader: "uniform float t,a;uniform vec3 farbe,nebel;uniform vec2 nebelz;varying vec2 v;varying vec3 vP,vN;" + (o.kopf || "") + W.RAUSCH + "void main(){vec4 c=vec4(farbe,1.);" + f + "c.a*=a*(1.-.85*smoothstep(nebelz.x,nebelz.y," + tiefe + "));gl_FragColor=c;}" });
    };

    /* ---------- Himmelskuppel: Farben je Gebiet, Sonne, Wolken, Sterne, ferne Umrisse ---------- */
    var HIMMEL = {
      1: "c=mix(vec3(1.,.86,.62),vec3(.36,.74,.96),smoothstep(-.02,.30,h));c=mix(c,vec3(.13,.40,.86),smoothstep(.22,.85,h));c+=vec3(1.,.82,.5)*(pow(so,6.)*.30+pow(so,60.)*.5);c=mix(c,vec3(1.,.98,.86),smoothstep(.9965,.9975,so));wolken(c,d,h,vec3(1.,.99,.95),vec3(.72,.80,.97),.50,1.);",
      2: "c=mix(vec3(1.,.34,.60),vec3(.44,.15,.66),smoothstep(-.02,.22,h));c=mix(c,vec3(.10,.08,.36),smoothstep(.15,.6,h));c=mix(c,vec3(.03,.04,.18),smoothstep(.5,1.,h));sterne(c,d,h);vec3 m=normalize(vec3(-.5,.42,-.75));float mo=dot(d,m);c+=vec3(.55,.42,1.)*pow(max(mo,0.),30.)*.6;c=mix(c,vec3(1.,.94,.88)-.14*fb(d.xy*40.),smoothstep(.9925,.9932,mo));umriss(c,h,az*9.,.10,.20,vec3(.30,.13,.50),1.);umriss(c,h,az*15.+4.,.05,.16,vec3(.17,.09,.38),1.);",
      3: "c=mix(vec3(.05,.42,.50),vec3(.04,.14,.32),smoothstep(-.1,.4,h));c=mix(c,vec3(.02,.04,.14),smoothstep(.3,.9,h));float ad=.5+.5*sin(az*7.+fb(vec2(az*4.,h*6.))*6.);c+=vec3(.2,.9,.9)*pow(ad,9.)*.25*(1.-abs(h));vec2 g=vec2(az*14.,h*22.),gi=floor(g);float s=h2(gi);c+=mix(vec3(.5,1.,.95),vec3(1.,.5,.95),h2(gi+3.))*step(.86,s)*smoothstep(.28,0.,length(fract(g)-.5))*(.5+.5*sin(t*1.5+s*60.));umriss(c,h,az*6.,.10,.35,vec3(.05,.22,.38),2.);",
      4: "c=mix(vec3(1.,.80,.88),vec3(.74,.72,1.),smoothstep(-.02,.35,h));c=mix(c,vec3(.45,.55,.98),smoothstep(.3,.95,h));c+=vec3(1.,.85,.6)*(pow(so,8.)*.25);wolken(c,d,h,vec3(1.,.95,.98),vec3(1.,.70,.86),.44,1.2);float rb=length(vec2(atan(d.x,-d.z)*.8-.3,h+.25))-.72;for(int i=0;i<6;i++){float k=float(i);vec3 f=.6+.4*cos(6.283*(k/6.+vec3(0.,.33,.67)));c=mix(c,f,.5*smoothstep(.018,.0,abs(rb-k*.028))*smoothstep(-.02,.1,h)*step(d.z,0.));}umriss(c,h,az*5.,.02,.16,vec3(.86,.60,.86),2.);",
      5: "c=mix(vec3(.86,.93,1.),vec3(.44,.62,.92),smoothstep(-.02,.28,h));c=mix(c,vec3(.13,.24,.60),smoothstep(.25,.9,h));for(int i=0;i<3;i++){float k=float(i),y=.34+.10*k+.09*sin(az*(2.+k)+t*.12+k*2.);c+=mix(vec3(.2,1.,.7),vec3(.6,.4,1.),k*.5)*exp(-abs(h-y)*(12.+20.*step(h,y)))*(.35+.3*sin(az*30.+t*.6+k*5.)*fb(vec2(az*9.,t*.2)))*.6;}sterne(c,d,h);umriss(c,h,az*3.5,.06,.30,vec3(.62,.75,.96),3.);umriss(c,h,az*6.+3.,.02,.17,vec3(.44,.58,.88),3.);wolken(c,d,h,vec3(.96,.98,1.),vec3(.60,.70,.92),.56,.8);",
      6: "c=mix(vec3(.30,.10,.46),vec3(.10,.05,.28),smoothstep(-.5,.4,h));float n1=fb(d.xy*2.4+d.z*1.7+t*.006),n2_=fb(d.zy*3.1-d.x*2.+4.);c+=vec3(1.,.30,.70)*smoothstep(.42,.8,n1)*.55+vec3(.15,.6,1.)*smoothstep(.45,.85,n2_)*.55;float mw=abs(dot(d,normalize(vec3(.5,.7,.5))));c+=vec3(1.,.85,.95)*exp(-mw*7.)*fb(d.xz*9.)*.55;sterne(c,d,h);sterne(c,d.zyx,h);vec3 pl=normalize(vec3(.6,.30,-.74));float p=dot(d,pl);vec3 q=normalize(cross(pl,vec3(0,1,0))),w=cross(q,pl);vec2 e=vec2(dot(d,q),dot(d,w));float r=length(e);c=mix(c,mix(vec3(1.,.72,.50),vec3(.80,.30,.62),smoothstep(-.12,.12,-e.x*.6-e.y)+.22*sin(e.y*70.+fb(e*20.)*4.)),step(0.,p)*smoothstep(.152,.149,r));float rr=length(vec2(e.x*.9+e.y*.25,(e.y-e.x*.28)*4.));c=mix(c,vec3(1.,.90,.72),step(0.,p)*smoothstep(.03,.0,abs(rr-.25))*.75*(1.-step(r,.15)*step(0.,e.y-e.x*.28)));"
    };
    W.himmel = function (nr) {
      var g = new T.SphereGeometry(1, 40, 24), m = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, depthTest: false, uniforms: { t: U.t, richtung: U.richtung, nebel: U.nebel, blitz: { value: 0 }, puls: U.puls }, vertexShader: "varying vec3 d0;void main(){d0=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p;}",
        fragmentShader: "uniform float t,blitz,puls;uniform vec3 richtung,nebel;varying vec3 d0;" + W.RAUSCH +
          "void sterne(inout vec3 c,vec3 d,float h){vec2 g=vec2(atan(d.x,-d.z)*26.,asin(clamp(d.y,-1.,1.))*34.),i=floor(g),f=fract(g)-.5;float s=h2(i);vec2 o=(vec2(h2(i+3.),h2(i+7.))-.5)*.6;c+=vec3(1.,.95,1.)*step(.84,s)*smoothstep(.14,0.,length(f-o))*(.5+.5*sin(t*2.+s*300.))*smoothstep(.12,.4,h+.1);}" +
          "void wolken(inout vec3 c,vec3 d,float h,vec3 a,vec3 b,float gr,float dz){if(h<.01)return;vec2 q=d.xz/(h+.12)*1.15*dz+t*.012;float w=fb(q)+.32*fb(q*2.9+4.)-.13,k=fb(q+vec2(.12,-.16));float al=smoothstep(gr,gr+.10,w)*smoothstep(.02,.16,h);c=mix(c,mix(a,b,smoothstep(gr-.1,gr+.34,k)),al*.92);}" +
          "void umriss(inout vec3 c,float h,float x,float lo,float ho,vec3 f,float art){float y=art<1.5?h2(vec2(floor(x*3.),3.))*step(.06,fract(x*3.)):art<2.5?pow(n2(vec2(x*2.,1.)),1.4)*.8+.2*n2(vec2(x*7.,2.)):abs(fract(x*.5)-.5)*1.2*(.5+.5*h2(vec2(floor(x*.5),1.)))+.35*n2(vec2(x*4.,5.));float z=lo+(ho-lo)*y;float a=smoothstep(z,z-.004,h);vec3 g=mix(f,nebel,smoothstep(.14,-.02,h)*.75);if(art<1.5){vec2 k=vec2(fract(x*3.)*5.,h*130.);float an=step(.6,h2(floor(k)+floor(x*3.)*7.))*step(.25,fract(k.x))*step(.35,fract(k.y));g=mix(g,mix(vec3(1.,.84,.5),vec3(.4,.95,1.),step(.6,h2(floor(k)+9.))),an*.7*smoothstep(0.,.05,h));}else if(art>2.5)g=mix(g,vec3(1.),smoothstep(z-.07,z-.02,h-.02*n2(vec2(x*30.,h*50.)))*.75);c=mix(c,g,a);}" +
          "void main(){vec3 d=normalize(d0),c;float h=d.y,az=atan(d.x,-d.z)*2.,so=max(0.,dot(d,richtung));" + HIMMEL[nr] + "c=mix(c,nebel,smoothstep(.055,-.03,h)*" + (nr === 6 ? "0." : ".9") + ");c+=vec3(.8,.85,1.)*blitz*.6;gl_FragColor=vec4(c,1.);}" });
      m.defines = {}; var o = new T.Mesh(g, m); o.frustumCulled = false; o.renderOrder = -100; return o;
    };
    /* Wasser, Kristallsee, Wolkenmeer, Zuckerguss */
    W.wasser = function (nr) {
      var F = { 1: ["#1cc6d8", "#0a6fb8", "#eaffff"], 3: ["#2affe0", "#0a3f6a", "#ff8af0"], 4: ["#ffb8dc", "#ff7ab8", "#ffffff"], 5: ["#bfe4ff", "#7fb0ea", "#ffffff"], 2: ["#3a1a6a", "#140a38", "#ff6fd0"] }[nr] || ["#4a2a9a", "#1a0f4a", "#ffffff"];
      return new T.ShaderMaterial({ uniforms: { t: U.t, nebel: U.nebel, nebelz: U.nebelz, richtung: U.richtung, a: { value: new T.Color(F[0]) }, b: { value: new T.Color(F[1]) }, s: { value: new T.Color(F[2]) } }, vertexShader: "varying vec3 vP;void main(){vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}",
        fragmentShader: "uniform float t;uniform vec3 nebel,a,b,s,richtung;uniform vec2 nebelz;varying vec3 vP;" + W.RAUSCH + "void main(){vec2 p=vP.xz;vec3 v=normalize(cameraPosition-vP);float n=fb(p*.05+t*.05),w=fb(p*.22+vec2(t*.25,-t*.18)),w2=fb(p*.31-vec2(t*.2,t*.11));float li=1.-smoothstep(.0,.055,abs(w-w2));vec3 c=mix(b,a,smoothstep(.2,.8,n)*.7+.3*v.y);c=mix(c,s,li*.5*smoothstep(170.,20.,distance(cameraPosition,vP)));vec3 no=normalize(vec3((w-.5)*.35,1.,(w2-.5)*.35));c+=s*pow(max(0.,dot(reflect(-v,no),richtung)),60.)*.8;c=mix(c,nebel,smoothstep(nebelz.x,nebelz.y*1.5,distance(cameraPosition,vP))*.95);gl_FragColor=vec4(c,1.);}" });
    };
    return W;
  };
})(window);
