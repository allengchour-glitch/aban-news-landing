/* Neon Jump · Kampagne: ein Schattierer für alles (Figuren, Böden, Modelle), dazu Werkzeuge zum Bauen von Formen. */
(function (root) {
  "use strict";
  root.JumpWerk = function (T) {
    var W = {}, F = function (c) { return { value: new T.Color(c) }; };
    var U = W.U = { t: { value: 0 }, sonne: F("#ffd9b0"), oben: F("#8a7ac8"), unten: F("#3a2a5a"), nebel: F("#7a3a7a"), rand: F("#ffd0f0"), nebelz: { value: new T.Vector2(26, 110) }, richtung: { value: new T.Vector3(-0.42, 0.72, 0.55).normalize() }, puls: { value: 0 }, wind: { value: 1 }, linie: { value: 900 }, held: { value: [new T.Vector3(0, -99, 0), new T.Vector3(0, -99, 0)] } };
    W.RAUSCH = "float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return n2(p)*.55+n2(p*2.1+3.1)*.3+n2(p*4.3+7.7)*.15;}";
    var KOPF = "uniform float t,puls;uniform vec3 sonne,oben,unten,nebel,rand,richtung;uniform vec2 nebelz;varying vec3 vF,vN,vP;varying float vL;";
    var LICHT = "vec3 licht(vec3 f,vec3 n,float l,float rs){vec3 v=normalize(cameraPosition-vP);float d=dot(n,richtung),k=smoothstep(-.12,.22,d)*.5+smoothstep(.25,.8,d)*.5;vec3 c=f*(mix(unten,oben,n.y*.5+.5)+sonne*k);float r=pow(1.-max(0.,dot(n,v)),3.);c+=rand*r*rs*(.35+.65*max(0.,n.y*.5+.5));return mix(c,f*(1.15+.25*puls),clamp(l,0.,1.));}vec3 dunst(vec3 c,float l){float f=min(.84,smoothstep(nebelz.x,nebelz.y,cameraPosition.z-vP.z));return mix(c,nebel,f*(1.-.45*l));}";
    /* Wind: Attribut biege sagt, wie stark ein Punkt schwingt; Gras weicht den Helden aus */
    var WIND = "attribute float biege;uniform float wind;uniform vec3 held[2];void wehe(inout vec4 w){if(biege>0.){float q=biege*wind;w.x+=(sin(t*1.6+w.x*.35+w.z*.8)*.65+sin(t*3.3+w.x*.8+w.y)*.35)*q;w.y+=sin(t*2.1+w.x*.6)*q*.18;for(int i=0;i<2;i++){vec2 d=w.xy-held[i].xy;float e=exp(-dot(d,d)*.8)*min(1.,biege*5.)*smoothstep(5.,2.5,abs(w.z));w.x+=sign(d.x)*e*.38;w.y-=e*.16;}}}";
    W.VERT = "attribute vec3 farbe;attribute float leucht;uniform float t;" + WIND + "varying vec3 vF,vN,vP;varying float vL;void main(){vec4 p=vec4(position,1.);vec3 n=normal;vF=farbe;vL=leucht;\n#ifdef USE_INSTANCING\np=instanceMatrix*p;n=mat3(instanceMatrix)*n;\n#ifdef USE_INSTANCING_COLOR\nvF*=instanceColor;\n#endif\n#endif\nvec4 w=modelMatrix*p;wehe(w);vP=w.xyz;vN=normalize(mat3(modelMatrix)*n);gl_Position=projectionMatrix*viewMatrix*w;}";
    W.KOPF = KOPF; W.LICHT = LICHT;
    /* Grundstoff. o: rand (Kantenlicht), wiege (Pflanzen im Wind), klar (durchsichtig), sowie alles von ShaderMaterial */
    W.stoff = function (o) {
      o = o || {}; var d = {}; if (o.pinsel) d.PINSEL = 1; if (o.tusche !== 0) d.TUSCHE = 1; /* tusche: Stärke der Innenlinie, 0 = keine */
      var m = new T.ShaderMaterial({ defines: d, uniforms: Object.assign({ rs: { value: o.rand === undefined ? 0.55 : o.rand }, klar: { value: o.klar === undefined ? 1 : o.klar }, blitz: { value: 0 }, fern: { value: o.fern || 0 }, ton: { value: new T.Color("#fff") }, tusche: { value: o.tusche === undefined ? 1 : o.tusche } }, U), vertexShader: W.VERT,
        fragmentShader: KOPF + "uniform float rs,klar,blitz,fern,linie,tusche;uniform vec3 ton;" + LICHT + "\n#ifdef PINSEL\n" + W.RAUSCH + "\n#endif\n" + "void main(){vec3 f=vF*ton;\n#ifdef PINSEL\nf*=.86+.28*fb(vP.xy*vec2(1.1,1.6)+vP.z*1.7);\n#endif\nvec3 nn=normalize(vN)*(gl_FrontFacing?1.:-1.),c=licht(f,nn,vL,rs);\n#ifdef TUSCHE\nfloat e=dot(nn,normalize(cameraPosition-vP)),px=linie*tusche/max(4.,cameraPosition.z-vP.z),ab=e/max(1e-4,fwidth(e))*.5;c=mix(c,vec3(.09,.05,.17)+f*.10,(1.-smoothstep(px-.5,px+.7,ab))*step(e,.62)*(1.-smoothstep(.35,.7,vL))*(1.-smoothstep(nebelz.x*.8,nebelz.x*1.5,cameraPosition.z-vP.z)));\n#endif\nc=mix(mix(dunst(c,vL),nebel,fern*(1.-.5*vL)),vec3(1.),blitz);gl_FragColor=vec4(c,klar);}", side: o.beide ? T.DoubleSide : T.FrontSide, transparent: o.klar !== undefined, extensions: { derivatives: true } });
      if (o.klar !== undefined && !o.tiefe) m.depthWrite = false; return m;
    };
    /* Kontur: dieselbe Form, entlang der Normalen aufgeblasen, nur Rückseiten. Die Linie bleibt am Bildschirm fast gleich stark, egal wie nah die Kamera ist.
       tief schiebt sie im Bild nach hinten, damit sie nur aussen erscheint und nirgends durch die Oberfläche sticht. */
    W.kontur = function (dicke, farbe, tief) {
      return new T.ShaderMaterial({ uniforms: { d: { value: dicke }, tief: { value: tief === undefined ? 0.16 : tief }, c: F(farbe || "#170d2b"), nebel: U.nebel, nebelz: U.nebelz, t: U.t, wind: U.wind, held: U.held }, side: T.BackSide, vertexShader: "uniform float d,t,tief;varying float z;" + WIND + "void main(){vec4 w=modelMatrix*vec4(position,1.);wehe(w);z=cameraPosition.z-w.z;w.xyz+=normalize(mat3(modelMatrix)*normal)*d*clamp(z/22.,.28,2.2);vec4 v=viewMatrix*w;gl_Position=projectionMatrix*v;v.z-=tief;vec4 h=projectionMatrix*v;gl_Position.z=h.z/h.w*gl_Position.w;}", fragmentShader: "uniform vec3 c,nebel;uniform vec2 nebelz;varying float z;void main(){gl_FragColor=vec4(mix(c,nebel,smoothstep(nebelz.x,nebelz.y,z)),1.);}" });
    };
    /* sammelt Formen mit Farbe und Leuchtkraft in einer einzigen Geometrie */
    W.bau = function () {
      var P = [], N = [], C = [], G = [], B = [], I = [], n = 0, m = new T.Matrix4(), nm = new T.Matrix3(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), c = new T.Color(), s = new T.Vector3(), o3 = new T.Vector3();
      var b = {
        biege: 0, /* Zahl oder Funktion(x, y, z) für alles, was danach kommt */
        /* ort [x,y,z], dreh [x,y,z], mass Zahl oder [x,y,z], leucht 0..1, farbe2: Verlauf nach oben */
        rein: function (geo, farbe, ort, dreh, mass, leucht, farbe2) {
          ort = ort || [0, 0, 0]; dreh = dreh || [0, 0, 0]; mass = mass === undefined ? [1, 1, 1] : typeof mass === "number" ? [mass, mass, mass] : mass;
          m.compose(o3.fromArray(ort), q.setFromEuler(e.set(dreh[0], dreh[1], dreh[2])), s.fromArray(mass)); return b.mit(geo, m, farbe, leucht, farbe2);
        },
        mit: function (geo, mat, farbe, leucht, farbe2) {
          var p = geo.attributes.position, g = geo.attributes.normal, fb = geo.attributes.biege, i, k = p.count, fc = geo.attributes.farbe, fl = geo.attributes.leucht, c1 = new T.Color(farbe || "#fff"), c2 = farbe2 && new T.Color(farbe2), lo = 1e9, hi = -1e9; nm.getNormalMatrix(mat);
          if (c2) for (i = 0; i < k; i++) { lo = Math.min(lo, p.getY(i)); hi = Math.max(hi, p.getY(i)); }
          for (i = 0; i < k; i++) { v.fromBufferAttribute(p, i).applyMatrix4(mat); P.push(v.x, v.y, v.z); B.push(fb ? fb.getX(i) : typeof b.biege === "function" ? b.biege(v.x, v.y, v.z) : b.biege); v.fromBufferAttribute(g, i).applyMatrix3(nm).normalize(); N.push(v.x, v.y, v.z); if (fc) c.setRGB(fc.getX(i) * c1.r, fc.getY(i) * c1.g, fc.getZ(i) * c1.b); else if (c2) c.copy(c1).lerp(c2, (p.getY(i) - lo) / (hi - lo || 1)); else c.copy(c1); C.push(c.r, c.g, c.b); G.push(leucht !== undefined ? leucht : fl ? fl.getX(i) : 0); }
          if (geo.index) for (i = 0; i < geo.index.count; i++) I.push(geo.index.getX(i) + n); else for (i = 0; i < k; i++) I.push(i + n);
          if (mat.determinant() < 0) for (i = I.length - (geo.index ? geo.index.count : k); i < I.length; i += 3) { var x = I[i]; I[i] = I[i + 1]; I[i + 1] = x; }
          n += k; return b;
        },
        leer: function () { return !n; }, zahl: function () { return n; },
        fertig: function () { var g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(N, 3)); g.setAttribute("farbe", new T.Float32BufferAttribute(C, 3)); g.setAttribute("leucht", new T.Float32BufferAttribute(G, 1)); if (B.some(function (x) { return x; })) g.setAttribute("biege", new T.Float32BufferAttribute(B, 1)); g.setIndex(n > 65535 ? new T.Uint32BufferAttribute(I, 1) : new T.Uint16BufferAttribute(I, 1)); return g; }
      };
      return b;
    };
    /* Kapsel: hängt vom Ursprung nach unten, oben Radius a, unten Radius b */
    W.kapsel = function (a, b, l, seg) { var p = [], i, n = 5; for (i = 0; i <= n; i++) { var w = i / n * Math.PI / 2; p.push(new T.Vector2(Math.max(1e-4, Math.sin(w) * b), -l - Math.cos(w) * b)); } for (i = 0; i <= n; i++) { w = i / n * Math.PI / 2; p.push(new T.Vector2(Math.max(1e-4, Math.cos(w) * a), Math.sin(w) * a)); } return new T.LatheGeometry(p, seg || 14); };
    W.drehform = function (l, seg) { if (l[0][1] > l[l.length - 1][1]) l = l.slice().reverse(); return new T.LatheGeometry(l.map(function (q) { return new T.Vector2(Math.max(1e-4, q[0]), q[1]); }), seg || 20); };
    /* Schlauch mit wechselnder Dicke entlang einer Kurve durch Punkte */
    W.schlauch = function (pkt, dick, seg, rund) {
      var k = new T.CatmullRomCurve3(pkt.map(function (q) { return new T.Vector3(q[0], q[1], q[2] || 0); })), P = [], I = [], i, j; seg = seg || 14; rund = rund || 10; var f = k.computeFrenetFrames(seg, false), g = new T.BufferGeometry(), o = new T.Vector3();
      for (i = 0; i <= seg; i++) { var u = i / seg, c = k.getPoint(u), d = u * (dick.length - 1), a = Math.min(dick.length - 2, Math.floor(d)), r = dick[a] + (dick[a + 1] - dick[a]) * (d - a); for (j = 0; j <= rund; j++) { var w = j / rund * 6.28318; o.copy(c).addScaledVector(f.normals[i], Math.cos(w) * r).addScaledVector(f.binormals[i], Math.sin(w) * r); P.push(o.x, o.y, o.z); } }
      for (i = 0; i < seg; i++) for (j = 0; j < rund; j++) { var x = i * (rund + 1) + j; I.push(x, x + 1, x + rund + 1, x + 1, x + rund + 2, x + rund + 1); }
      g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
    };
    /* Quader mit runden Kanten und durchgehend glatten Normalen, damit die Kontur nirgends aufreisst */
    W.kiste = function (b, h, t, r, fein) {
      r = Math.min(r || 0.08, b / 2, h / 2, t / 2); var m = [b / 2 - r, h / 2 - r, t / 2 - r], w = fein ? [-1, -0.414, 0, 0, 0.414, 1] : [-1, 0, 0, 1], n = w.length, P = [], N = [], I = [], f, i, j, k;
      for (f = 0; f < 6; f++) { var a = f >> 1, u = (a + 1) % 3, v = (a + 2) % 3, s = f & 1 ? -1 : 1, z = P.length / 3; for (i = 0; i < n; i++) for (j = 0; j < n; j++) { var d = [0, 0, 0], o = [0, 0, 0], l = Math.hypot(w[i], w[j], 1); d[a] = s / l; d[u] = w[i] / l; d[v] = w[j] / l; o[a] = s * m[a]; o[u] = i < n / 2 ? -m[u] : m[u]; o[v] = j < n / 2 ? -m[v] : m[v]; for (k = 0; k < 3; k++) { P.push(o[k] + d[k] * r); N.push(d[k]); } if (i < n - 1 && j < n - 1) { var q = z + i * n + j; if (s > 0) I.push(q, q + n, q + 1, q + 1, q + n, q + n + 1); else I.push(q, q + 1, q + n, q + 1, q + n + 1, q + n); } } }
      var g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(N, 3)); g.setIndex(I); return g;
    };
    /* dieselbe Form mit gemittelten Normalen: für Konturen um harte Kanten */
    W.glatt = function (geo) { var p = geo.attributes.position, n = geo.attributes.normal, h = {}, i, k, q, g = geo.clone(), o = g.attributes.normal; for (i = 0; i < p.count; i++) { k = Math.round(p.getX(i) * 50) + "," + Math.round(p.getY(i) * 50) + "," + Math.round(p.getZ(i) * 50); q = h[k] = h[k] || [0, 0, 0]; q[0] += n.getX(i); q[1] += n.getY(i); q[2] += n.getZ(i); } for (i = 0; i < p.count; i++) { k = Math.round(p.getX(i) * 50) + "," + Math.round(p.getY(i) * 50) + "," + Math.round(p.getZ(i) * 50); q = h[k]; var l = Math.hypot(q[0], q[1], q[2]) || 1; o.setXYZ(i, q[0] / l, q[1] / l, q[2] / l); } return g; };
    W.mesh = function (geo, stoff) { var m = new T.Mesh(geo, stoff); return m; };
    return W;
  };
})(window);
