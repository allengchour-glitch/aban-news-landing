/* Neon Jump · Kampagne: ein Schattierer für alles (Figuren, Böden, Modelle), dazu Werkzeuge zum Bauen von Formen. */
(function (root) {
  "use strict";
  root.JumpWerk = function (T) {
    var W = {}, F = function (c) { return { value: new T.Color(c) }; };
    var U = W.U = { t: { value: 0 }, sonne: F("#ffd9b0"), oben: F("#8a7ac8"), unten: F("#3a2a5a"), nebel: F("#7a3a7a"), rand: F("#ffd0f0"), nebelz: { value: new T.Vector2(26, 110) }, richtung: { value: new T.Vector3(-0.42, 0.72, 0.55).normalize() }, puls: { value: 0 } };
    W.RAUSCH = "float h2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return n2(p)*.55+n2(p*2.1+3.1)*.3+n2(p*4.3+7.7)*.15;}";
    var KOPF = "uniform float t,puls;uniform vec3 sonne,oben,unten,nebel,rand,richtung;uniform vec2 nebelz;varying vec3 vF,vN,vP;varying float vL;";
    var LICHT = "vec3 licht(vec3 f,vec3 n,float l,float rs){vec3 v=normalize(cameraPosition-vP);float d=dot(n,richtung),k=smoothstep(-.12,.22,d)*.5+smoothstep(.25,.8,d)*.5;vec3 c=f*(mix(unten,oben,n.y*.5+.5)+sonne*k);float r=pow(1.-max(0.,dot(n,v)),3.);c+=rand*r*rs*(.35+.65*max(0.,n.y*.5+.5));return mix(c,f*(1.15+.25*puls),clamp(l,0.,1.));}vec3 dunst(vec3 c,float l){float f=smoothstep(nebelz.x,nebelz.y,cameraPosition.z-vP.z);return mix(c,nebel,f*(1.-.45*l));}";
    W.VERT = "attribute vec3 farbe;attribute float leucht;" + "uniform float t;varying vec3 vF,vN,vP;varying float vL;void main(){vec4 p=vec4(position,1.);vec3 n=normal;vF=farbe;vL=leucht;\n#ifdef USE_INSTANCING\np=instanceMatrix*p;n=mat3(instanceMatrix)*n;\n#ifdef USE_INSTANCING_COLOR\nvF*=instanceColor;\n#endif\n#endif\nvec4 w=modelMatrix*p;\n#ifdef WIEGE\nfloat q=max(0.,position.y);w.x+=sin(t*1.7+w.x*.4+w.z)*q*WIEGE;\n#endif\nvP=w.xyz;vN=normalize(mat3(modelMatrix)*n);gl_Position=projectionMatrix*viewMatrix*w;}";
    W.KOPF = KOPF; W.LICHT = LICHT;
    /* Grundstoff. o: rand (Kantenlicht), wiege (Pflanzen im Wind), klar (durchsichtig), sowie alles von ShaderMaterial */
    W.stoff = function (o) {
      o = o || {}; var d = {}; if (o.wiege) d.WIEGE = o.wiege.toFixed(3);
      var m = new T.ShaderMaterial({ defines: d, uniforms: Object.assign({ rs: { value: o.rand === undefined ? 0.55 : o.rand }, klar: { value: o.klar === undefined ? 1 : o.klar }, blitz: { value: 0 }, ton: { value: new T.Color("#fff") } }, U), vertexShader: W.VERT,
        fragmentShader: KOPF + "uniform float rs,klar,blitz;uniform vec3 ton;" + LICHT + "void main(){vec3 c=licht(vF*ton,normalize(vN)*(gl_FrontFacing?1.:-1.),vL,rs);c=mix(dunst(c,vL),vec3(1.),blitz);gl_FragColor=vec4(c,klar);}", side: o.beide ? T.DoubleSide : T.FrontSide, transparent: o.klar !== undefined });
      if (o.klar !== undefined && !o.tiefe) m.depthWrite = false; return m;
    };
    /* Kontur: dieselbe Form, entlang der Normalen aufgeblasen, nur Rückseiten */
    W.kontur = function (dicke, farbe) {
      return new T.ShaderMaterial({ uniforms: { d: { value: dicke }, c: F(farbe || "#170d2b"), nebel: U.nebel, nebelz: U.nebelz }, side: T.BackSide, vertexShader: "uniform float d;varying float z;void main(){vec4 w=modelMatrix*vec4(position,1.);w.xyz+=normalize(mat3(modelMatrix)*normal)*d;z=cameraPosition.z-w.z;gl_Position=projectionMatrix*viewMatrix*w;}", fragmentShader: "uniform vec3 c,nebel;uniform vec2 nebelz;varying float z;void main(){gl_FragColor=vec4(mix(c,nebel,smoothstep(nebelz.x,nebelz.y,z)),1.);}" });
    };
    /* sammelt Formen mit Farbe und Leuchtkraft in einer einzigen Geometrie */
    W.bau = function () {
      var P = [], N = [], C = [], G = [], I = [], n = 0, m = new T.Matrix4(), nm = new T.Matrix3(), q = new T.Quaternion(), e = new T.Euler(), v = new T.Vector3(), c = new T.Color(), s = new T.Vector3(), o3 = new T.Vector3();
      var b = {
        /* ort [x,y,z], dreh [x,y,z], mass Zahl oder [x,y,z], leucht 0..1, farbe2: Verlauf nach oben */
        rein: function (geo, farbe, ort, dreh, mass, leucht, farbe2) {
          ort = ort || [0, 0, 0]; dreh = dreh || [0, 0, 0]; mass = mass === undefined ? [1, 1, 1] : typeof mass === "number" ? [mass, mass, mass] : mass;
          m.compose(o3.fromArray(ort), q.setFromEuler(e.set(dreh[0], dreh[1], dreh[2])), s.fromArray(mass)); return b.mit(geo, m, farbe, leucht, farbe2);
        },
        mit: function (geo, mat, farbe, leucht, farbe2) {
          var p = geo.attributes.position, g = geo.attributes.normal, i, k = p.count, fc = geo.attributes.farbe, fl = geo.attributes.leucht, c1 = new T.Color(farbe || "#fff"), c2 = farbe2 && new T.Color(farbe2), lo = 1e9, hi = -1e9; nm.getNormalMatrix(mat);
          if (c2) for (i = 0; i < k; i++) { lo = Math.min(lo, p.getY(i)); hi = Math.max(hi, p.getY(i)); }
          for (i = 0; i < k; i++) { v.fromBufferAttribute(p, i).applyMatrix4(mat); P.push(v.x, v.y, v.z); v.fromBufferAttribute(g, i).applyMatrix3(nm).normalize(); N.push(v.x, v.y, v.z); if (fc) c.setRGB(fc.getX(i) * c1.r, fc.getY(i) * c1.g, fc.getZ(i) * c1.b); else if (c2) c.copy(c1).lerp(c2, (p.getY(i) - lo) / (hi - lo || 1)); else c.copy(c1); C.push(c.r, c.g, c.b); G.push(leucht !== undefined ? leucht : fl ? fl.getX(i) : 0); }
          if (geo.index) for (i = 0; i < geo.index.count; i++) I.push(geo.index.getX(i) + n); else for (i = 0; i < k; i++) I.push(i + n);
          if (mat.determinant() < 0) for (i = I.length - (geo.index ? geo.index.count : k); i < I.length; i += 3) { var x = I[i]; I[i] = I[i + 1]; I[i + 1] = x; }
          n += k; return b;
        },
        leer: function () { return !n; },
        fertig: function () { var g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setAttribute("normal", new T.Float32BufferAttribute(N, 3)); g.setAttribute("farbe", new T.Float32BufferAttribute(C, 3)); g.setAttribute("leucht", new T.Float32BufferAttribute(G, 1)); g.setIndex(n > 65535 ? new T.Uint32BufferAttribute(I, 1) : new T.Uint16BufferAttribute(I, 1)); return g; }
      };
      return b;
    };
    /* Kapsel: hängt vom Ursprung nach unten, oben Radius a, unten Radius b */
    W.kapsel = function (a, b, l, seg) { var p = [], i, n = 5; for (i = 0; i <= n; i++) { var w = i / n * Math.PI / 2; p.push(new T.Vector2(Math.max(1e-4, Math.sin(w) * b), -l - Math.cos(w) * b)); } for (i = 0; i <= n; i++) { w = i / n * Math.PI / 2; p.push(new T.Vector2(Math.max(1e-4, Math.cos(w) * a), Math.sin(w) * a)); } return new T.LatheGeometry(p, seg || 14); };
    W.drehform = function (l, seg) { return new T.LatheGeometry(l.map(function (q) { return new T.Vector2(Math.max(1e-4, q[0]), q[1]); }), seg || 20); };
    /* Schlauch mit wechselnder Dicke entlang einer Kurve durch Punkte */
    W.schlauch = function (pkt, dick, seg, rund) {
      var k = new T.CatmullRomCurve3(pkt.map(function (q) { return new T.Vector3(q[0], q[1], q[2] || 0); })), P = [], I = [], i, j; seg = seg || 14; rund = rund || 10; var f = k.computeFrenetFrames(seg, false), g = new T.BufferGeometry(), o = new T.Vector3();
      for (i = 0; i <= seg; i++) { var u = i / seg, c = k.getPoint(u), d = u * (dick.length - 1), a = Math.min(dick.length - 2, Math.floor(d)), r = dick[a] + (dick[a + 1] - dick[a]) * (d - a); for (j = 0; j <= rund; j++) { var w = j / rund * 6.28318; o.copy(c).addScaledVector(f.normals[i], Math.cos(w) * r).addScaledVector(f.binormals[i], Math.sin(w) * r); P.push(o.x, o.y, o.z); } }
      for (i = 0; i < seg; i++) for (j = 0; j < rund; j++) { var x = i * (rund + 1) + j; I.push(x, x + 1, x + rund + 1, x + 1, x + rund + 2, x + rund + 1); }
      g.setAttribute("position", new T.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
    };
    /* Quader mit gefasten Kanten */
    W.kiste = function (b, h, t, r) {
      r = Math.min(r || 0.08, b / 2 - 0.001, h / 2 - 0.001); var s = new T.Shape(), x = -b / 2 + r, y = -h / 2 + r, B = b / 2 - r, H = h / 2 - r; s.absarc(x, y, r * 0.5, Math.PI, Math.PI * 1.5, false); s.absarc(B, y, r * 0.5, Math.PI * 1.5, Math.PI * 2, false); s.absarc(B, H, r * 0.5, 0, Math.PI * 0.5, false); s.absarc(x, H, r * 0.5, Math.PI * 0.5, Math.PI, false);
      var g = new T.ExtrudeGeometry(s, { depth: Math.max(0.001, t - r), bevelEnabled: true, bevelThickness: r / 2, bevelSize: r / 2, bevelSegments: 2, curveSegments: 3 }); g.translate(0, 0, -(t - r) / 2); g.computeVertexNormals(); return g;
    };
    W.mesh = function (geo, stoff) { var m = new T.Mesh(geo, stoff); return m; };
    return W;
  };
})(window);
