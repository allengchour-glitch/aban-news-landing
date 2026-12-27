/* Tempel der Zwei · Kampagne: 3D-Bühne. Zeigt einen Kernzustand, ändert ihn nie. */
(function (root) {
  "use strict";
  var U = 1.7;
  /* Aussehen je Welt */
  var LOOK = [
    { boden: ["#8d9c7b", "#7c8d70", "#9aa586"], wand: "#5d7058", kante: "#86a368", tief: "#0e2a26", nebel: "#4d8f78", himmel: "#cfe8d2", sonne: "#ffe5b0", glut: "#ffd58a", deko: ["th_farn", "nt_palm", "cc0_mushroom_red", "gy_urn", "th_vase"], saeule: "dk2_column", staub: "#b8f0b8" },
    { boden: ["#6f5a53", "#5f4c48", "#7b645a"], wand: "#46363a", kante: "#8a5a40", tief: "#2a0c08", nebel: "#b8431c", himmel: "#ffd0b0", sonne: "#ffc08a", glut: "#ff8a3c", deko: ["dk2_rocks", "dk2_stones", "gy_urn", "gy_lantern"], saeule: "bk_column", staub: "#ff9a4c" },
    { boden: ["#66789a", "#586a8c", "#7486a8"], wand: "#3c4a70", kante: "#7fa8d8", tief: "#081430", nebel: "#3a6fc4", himmel: "#cfe0ff", sonne: "#dfeaff", glut: "#9fe0ff", deko: ["nf_crystal", "nf_crystal_large", "nf_crystal", "dk2_stones"], saeule: "cc0_pillar", staub: "#9fd4ff" },
    { boden: ["#6b6283", "#5d5575", "#776e90"], wand: "#3b3452", kante: "#7f6ba6", tief: "#120a26", nebel: "#6a3fa8", himmel: "#d6c8f5", sonne: "#cbb8ff", glut: "#c79bff", deko: ["gy_lantern", "gy_urn", "gy_obelisk", "hd_lantern"], saeule: "gy_obelisk", staub: "#c4a0ff" },
    { boden: ["#bfa87e", "#ae9a6f", "#c9b489"], wand: "#8d7750", kante: "#e8cf90", tief: "#2a1c08", nebel: "#cf8c33", himmel: "#fbe7bd", sonne: "#fff0c8", glut: "#ffe08a", deko: ["th_vase3", "gy_urn", "dk2_banner", "th_farn"], saeule: "cc0_pillar", staub: "#ffe6a0" }
  ];
  var BOSS = { katze: ["th_katzenstatue", 3.4], geist: ["mn_ghost", 3.2] }; /* Koloss, Wachkugel und Seraph baut waechter() im Stil der Figuren */
  /* Farbe je Schaltkanal: Schalter und Tor tragen dieselbe Farbe und dasselbe Zeichen */
  var KANAL = ["#ffd166", "#7dd8ff", "#ff9ec4", "#a6f0a0", "#c9a2ff", "#ff9d5c"];
  var FEUER = "#ff9a3c", WASSER = "#59d0ff";

  root.TempelBuehne = function (T, canvas, opt) {
    opt = opt || {};
    var ruhig = !!opt.ruhig, klein = !!opt.klein, B = { U: U, look: LOOK };
    var ren = new T.WebGLRenderer({ canvas: canvas, antialias: !klein, powerPreference: "high-performance" });
    /* Farben gelten wie angegeben, ohne Umrechnung; Modelltexturen werden beim Laden angepasst */
    var soft = false; try { var gl = ren.getContext(), inf = gl.getExtension("WEBGL_debug_renderer_info"); soft = !!(inf && /swiftshader|llvmpipe|software/i.test(gl.getParameter(inf.UNMASKED_RENDERER_WEBGL))); } catch (e) {}
    var maxPR = Math.min(root.devicePixelRatio || 1, klein ? 1.5 : 1.75), PR = soft && !opt.voll ? Math.min(0.6, maxPR) : maxPR;
    ren.shadowMap.enabled = opt.voll || !soft; ren.shadowMap.type = T.PCFSoftShadowMap;
    var scene = new T.Scene(), cam = new T.PerspectiveCamera(42, 1, 0.3, 170);
    if (!ruhig) root.AbanLicht?.(T, scene, "tempel-kampagne");
    scene.fog = new T.Fog(0x102020, 34, 95);
    var hemi = new T.HemisphereLight(0xffffff, 0x3a4c48, 0.95), sun = new T.DirectionalLight(0xffffff, 0.92); scene.add(hemi, sun, sun.target);
    sun.castShadow = true; sun.shadow.mapSize.set(klein ? 1024 : 2048, klein ? 1024 : 2048); sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.05;
    var sc = sun.shadow.camera; sc.left = sc.bottom = -21; sc.right = sc.top = 21; sc.near = 1; sc.far = 70;
    var fx = root.TempelEffekte(T, scene, { klein: klein, ruhig: ruhig }); B.fx = fx;
    var welt = null, L = null, st = null, look = LOOK[0], objs = [], zeit = 0, tiles = null, auf = 1, W = 1, H = 1;
    var uni = { t: { value: 0 } };

    /* ---------- Werkstoffe ---------- */
    function tex(kind) {
      var c = document.createElement("canvas"), s = 128; c.width = c.height = s; var g = c.getContext("2d"), i, sd = 7;
      function rn() { sd = (sd * 16807) % 2147483647; return sd / 2147483647; }
      g.fillStyle = "#e6e6e6"; g.fillRect(0, 0, s, s);
      for (i = 0; i < 900; i++) { var v = 190 + rn() * 65 | 0; g.fillStyle = "rgba(" + v + "," + v + "," + v + ",.35)"; g.fillRect(rn() * s, rn() * s, 1 + rn() * 5, 1 + rn() * 4); }
      function rect(x, y, w, h) { g.strokeStyle = "rgba(20,20,20,.55)"; g.lineWidth = 3; g.strokeRect(x + 1, y + 1, w - 2, h - 2); g.strokeStyle = "rgba(255,255,255,.5)"; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x + 4, y + h - 4); g.lineTo(x + 4, y + 4); g.lineTo(x + w - 4, y + 4); g.stroke(); }
      if (kind === "wand") { rect(0, 0, 74, 42); rect(74, 0, 54, 42); rect(0, 42, 40, 44); rect(40, 42, 88, 44); rect(0, 86, 84, 42); rect(84, 86, 44, 42); }
      else {
        rect(0, 0, s, s);
        if (kind === "rune") { g.strokeStyle = "rgba(30,30,30,.4)"; g.lineWidth = 3; g.beginPath(); g.arc(64, 64, 34, 0, 7); g.stroke(); g.beginPath(); g.moveTo(64, 38); g.lineTo(86, 78); g.lineTo(42, 78); g.closePath(); g.stroke(); }
        g.strokeStyle = "rgba(30,30,30,.3)"; g.lineWidth = 1.2; g.beginPath(); var x = rn() * 128, y = 4; g.moveTo(x, y); for (i = 0; i < 6; i++) { x += (rn() - 0.5) * 34; y += 12; g.lineTo(x, y); } g.stroke();
      }
      var t = new T.CanvasTexture(c); t.anisotropy = 4; return t;
    }
    var TX = { boden: tex("boden"), wand: tex("wand"), rune: tex("rune") };
    function lam(col, em, ei) { return new T.MeshStandardMaterial({ color: col, roughness: 0.82, metalness: 0.02, emissive: em || 0x000000, emissiveIntensity: ei === undefined ? 1 : ei }); }
    function glow(col, o) { return new T.MeshBasicMaterial({ color: col, transparent: true, opacity: o === undefined ? 1 : o, blending: T.AdditiveBlending, depthWrite: false, side: T.DoubleSide }); }
    var weichTex = (function () { var c = document.createElement("canvas"); c.width = c.height = 64; var g = c.getContext("2d"), q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, "#fff"); q.addColorStop(0.4, "rgba(255,255,255,.35)"); q.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = q; g.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); })();
    function schein(col, s, o) { var m = new T.Sprite(new T.SpriteMaterial({ map: weichTex, color: col, blending: T.AdditiveBlending, depthWrite: false, transparent: true, opacity: o === undefined ? 0.7 : o })); m.scale.setScalar(s); m.renderOrder = 3; return m; }
    var NOISE = "float h2(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);}float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){return n2(p)*.55+n2(p*2.1+3.)*.3+n2(p*4.3+7.)*.15;}";
    function fluss(frag, extra) { return new T.ShaderMaterial(Object.assign({ uniforms: { t: uni.t, c1: { value: new T.Color("#fff") }, c2: { value: new T.Color("#000") } }, vertexShader: "varying vec3 w;varying vec2 u;void main(){u=uv;vec4 q=modelMatrix*vec4(position,1.);\n#ifdef USE_INSTANCING\nq=modelMatrix*instanceMatrix*vec4(position,1.);\n#endif\nw=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}", fragmentShader: "uniform float t;uniform vec3 c1,c2;varying vec3 w;varying vec2 u;" + NOISE + "void main(){" + frag + "}" }, extra || {})); }
    var mLava = fluss("vec2 p=w.xz*.9;float a=fb(p+vec2(t*.16,fb(p*1.4-t*.12)*1.6)),k=smoothstep(.42,.62,a);vec3 c=mix(vec3(.30,.035,.01),vec3(1.,.42,.05),k);c+=vec3(1.,.75,.25)*pow(smoothstep(.56,.8,a),2.)*1.3;gl_FragColor=vec4(c,1.);");
    var mWasser = fluss("vec2 p=w.xz*1.1;float a=fb(p+vec2(t*.22,t*.12)),b=fb(p*1.6-vec2(t*.18,-t*.2));float k=1.-abs(a-b)*5.;vec3 c=mix(vec3(.02,.20,.34),vec3(.10,.50,.68),a);c+=vec3(.65,.95,1.)*pow(max(0.,k),6.)*.55;gl_FragColor=vec4(c,.93);", { transparent: true });
    var mTief = fluss("vec2 p=w.xz*.07;float a=fb(p+vec2(t*.02,fb(p*2.+t*.03))),d=length(u-.5)*2.;vec3 c=mix(c2,c1,smoothstep(.35,.85,a)*.75);c=mix(c,c3,smoothstep(.12,.42,d));gl_FragColor=vec4(c,1.);", { depthWrite: false }); mTief.uniforms.c3 = { value: new T.Color() }; mTief.fragmentShader = "uniform vec3 c3;" + mTief.fragmentShader;
    var mStrahl = fluss("float a=abs(u.y-.5)*2.;float k=pow(1.-a,2.2)*(.7+.3*n2(vec2(w.x*2.-t*5.,w.z*2.+t*5.)))+pow(max(0.,1.-a*2.6),2.);gl_FragColor=vec4(c1*k,k);", { transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide });
    var mBlick = fluss("float a=abs(u.y-.5)*2.;float k=(1.-smoothstep(.65,1.,a))*(.30+.16*sin(u.x*c2.x*9.-t*9.))+smoothstep(.78,.92,a)*(1.-smoothstep(.92,1.,a))*.9;k*=smoothstep(0.,.04,u.x);gl_FragColor=vec4(c1*k*1.5,k);", { transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide });
    var mTor = fluss("vec2 p=u-.5;float r=length(p)*2.,a=atan(p.y,p.x);float s=.5+.5*sin(a*3.+r*9.-t*4.);float k=(1.-smoothstep(.75,1.,r))*(.12+.6*s)*(.4+r);gl_FragColor=vec4(c1*c1*k*1.15,k);", { transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide });

    /* ---------- Modelle ---------- */
    var loader = T.GLTFLoader ? new T.GLTFLoader() : null, cache = {}; T.Cache.enabled = true;
    function lade(name, frisch) {
      if (!loader) return Promise.reject();
      if (!frisch && cache[name]) return cache[name];
      var p = new Promise(function (ok, no) { loader.load("/models/" + name + ".glb", function (g) { g.scene.traverse(function (o) { if (o.isMesh) { o.castShadow = o.receiveShadow = true; if (o.material.metalness > 0.3) o.material.metalness = 0.15; if (!o.material.userData.um) { o.material.userData.um = 1; o.material.color.convertLinearToSRGB(); ["map", "emissiveMap"].forEach(function (n) { if (o.material[n]) { o.material[n].encoding = T.LinearEncoding; o.material[n].needsUpdate = true; } }); o.material.needsUpdate = true; } } }); ok(g); }, undefined, no); });
      if (!frisch) cache[name] = p; return p;
    }
    /* Modell auf Höhe h bringen und mittig auf den Boden stellen */
    function stelle(g, h, breit) {
      var o = new T.Group(), b = new T.Box3().setFromObject(g), s = b.getSize(new T.Vector3()); if (!(s.y > 0.001)) { g.scale.setScalar(h / 1.8); o.add(g); return o; }
      var k = h / s.y; if (breit) k = Math.min(k, breit / Math.max(s.x, s.z)); g.scale.multiplyScalar(k); b.setFromObject(g); g.position.x -= (b.min.x + b.max.x) / 2; g.position.z -= (b.min.z + b.max.z) / 2; g.position.y -= b.min.y; o.add(g); return o;
    }
    function modell(ziel, name, h, breit, dreh, danach) {
      var w = welt; lade(name).then(function (g) { if (welt !== w && ziel.userData.fest !== 1) return; var c = stelle(g.scene.clone(true), h, breit); c.rotation.y = dreh || 0; ziel.add(c); if (danach) danach(c, g); }, function () {});
    }

    /* ---------- Figuren ---------- */
    var held = [0, 1].map(function (i) {
      var g = root.TempleHeroes.create(T, { water: i === 1, color: i ? 0x59d0ff : 0xff9a3c }); g.scale.setScalar(0.98); g.rotation.order = "YXZ"; scene.add(g); g.traverse(function (o) { if (o.isMesh && o.name.indexOf("shadow") < 0 && !o.material.transparent) o.castShadow = true; });
      var l = new T.PointLight(i ? 0x59c8ff : 0xffa050, 0.55, 6.5); scene.add(l);
      var ring = new T.Mesh(new T.RingGeometry(0.62, 0.74, 40), glow(i ? WASSER : FEUER, 0.8)); ring.rotation.x = -Math.PI / 2; scene.add(ring);
      return { g: g, l: l, ring: ring, x: 0, z: 0, y: 0, ry: 0, an: null, sp: 0, idle: 0, weg: 0, hut: null };
    });
    B.held = held;
    B.anim = function (i, k, d, zu) { var h = held[i]; h.an = { k: k, t: 0, d: d }; if (zu) h.zu = Math.atan2(zu.x - h.x, zu.z - h.z); };
    B.schmuck = function (i, art) {
      var h = held[i], rig = h.g.userData.templeHero.rig; if (h.hut) { rig.remove(h.hut); h.hut = null; } if (!art) return;
      var o = new T.Group(), k, m;
      if (art === "blumen") { for (k = 0; k < 9; k++) { m = new T.Mesh(new T.SphereGeometry(0.075, 7, 5), lam(["#ff9ec4", "#fff3c4", "#c9a2ff"][k % 3])); m.position.set(Math.cos(k * 0.698) * 0.36, 0, Math.sin(k * 0.698) * 0.32); o.add(m); } o.position.y = 1.72; }
      if (art === "kristall") { for (k = 0; k < 7; k++) { m = new T.Mesh(new T.OctahedronGeometry(0.09), lam("#9fe8ff", "#3fb8ff", 0.9)); m.scale.y = 1.7 + (k % 2) * 0.9; m.position.set(Math.cos(k * 0.897) * 0.34, 0.08, Math.sin(k * 0.897) * 0.3); o.add(m); } o.position.y = 1.76; }
      if (art === "krone") { var gold = new T.MeshStandardMaterial({ color: "#ffd25a", metalness: 0.55, roughness: 0.3, emissive: "#7a4a00", emissiveIntensity: 0.6 }); m = new T.Mesh(new T.CylinderGeometry(0.36, 0.33, 0.14, 20, 1, true), gold); gold.side = T.DoubleSide; o.add(m); for (k = 0; k < 6; k++) { m = new T.Mesh(new T.ConeGeometry(0.07, 0.24, 5), gold); m.position.set(Math.cos(k * 1.047) * 0.34, 0.17, Math.sin(k * 1.047) * 0.34); o.add(m); } o.position.y = 1.8; }
      if (art === "heiligenschein") { m = new T.Mesh(new T.TorusGeometry(0.42, 0.035, 8, 40), new T.MeshBasicMaterial({ color: "#fff0a8" })); m.rotation.x = Math.PI / 2; o.add(m); o.add(schein("#ffe58a", 1.5, 0.35)); o.position.y = 2.2; }
      h.hut = o; rig.add(o);
    };
    B.spur = "funken";
    function spur(i, h) {
      var y = 0.2 + h.y, r = fx.r, c = i ? ["#8fe9ff", "#4cc4f5"] : ["#ffcf6a", "#ff8a3c"];
      if (B.spur === "blaetter") fx.t(h.x + r(-0.3, 0.3), y + 0.6, h.z + r(-0.3, 0.3), r(-0.4, 0.4), 0.5, r(-0.4, 0.4), 1.2, 0.2, ["#a8e07a", "#ffd27a", "#7fc86a"][Math.random() * 3 | 0], 4, -1.4, false, 0.16);
      else if (B.spur === "sterne") fx.t(h.x + r(-0.3, 0.3), y + r(0, 0.8), h.z + r(-0.3, 0.3), 0, 0.3, 0, 0.9, 0.42, "#fff2b0", 2, 0, true);
      else if (B.spur === "blitze") for (var k = 0; k < 2; k++) fx.t(h.x + r(-0.4, 0.4), y + r(0, 1.1), h.z + r(-0.4, 0.4), r(-3, 3), r(-1, 2), r(-3, 3), 0.22, 0.3, k ? "#d8f4ff" : "#a88cff", 2, 0, true);
      else if (B.spur === "regenbogen") fx.t(h.x, y + 0.3, h.z, 0, 0.1, 0, 1.1, 0.55, "hsl(" + (zeit * 160 % 360 | 0) + ",95%,62%)", 0, 0, true, 0.25);
      else fx.t(h.x + r(-0.2, 0.2), y, h.z + r(-0.2, 0.2), r(-0.3, 0.3), r(0.3, 1), r(-0.3, 0.3), 0.6, 0.26, c[Math.random() * 2 | 0], i ? 1 : 0, 0, !i);
    }
    function sm(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }
    function pose(i, dt) {
      var h = held[i], s = st && st.h[i], g = h.g, q = g.userData.templeHero, o = held[1 - i], fly = s && s.fly, a = h.an, mov = h.sp > 0.4 && !fly;
      root.TempleHeroes.animate(g, zeit + i * 0.7, mov ? dt * Math.max(0.7, Math.min(1.75, h.sp / 4.7)) : dt * 1.6, mov, ruhig);
      if (mov) { h.tritt = (h.tritt || 0) + h.sp * dt; if (h.tritt > 1.5) { h.tritt = 0; if (B.beiSchritt) B.beiSchritt(i); } } else h.tritt = 0.7;
      var A = q.arms, R = q.rig, Le = q.legs; R.position.set(0, R.position.y || 0, 0); R.rotation.set(0, 0, 0); R.scale.set(1, 1, 1); A[0].rotation.z = A[1].rotation.z = 0; h.y = 0;
      if (!ruhig && q.stride > 0.01 && !fly) { /* richtiges Laufen: grosse Schritte, Vorlage, Federn */ var lauf = q.stride * Math.min(1, h.sp / 6), sw = Math.sin(q.phase); R.rotation.x = 0.15 * lauf; R.position.y = Math.abs(Math.cos(q.phase)) * 0.09 * lauf; for (var lb = 0; lb < 2; lb++) { var se = lb ? 1 : -1; Le[lb].rotation.x = -se * sw * 0.72 * lauf; Le[lb].position.y += Math.max(0, se * Math.cos(q.phase)) * 0.1 * lauf; A[lb].rotation.x = se * sw * 0.8 * lauf; } }
      g.scale.setScalar(0.98); g.rotation.x = 0;
      if (mov) R.rotation.x = 0.1;
      if (s && s.push) { A[0].rotation.x = A[1].rotation.x = -1.45; R.rotation.x = 0.3; if (Math.random() < 0.3) fx.staub(h.x, 0, h.z, 2, 0.4); }
      if (fly) { /* Salto mit weitem Bogen */
        var f = Math.min(1, fly.t); h.y = Math.sin(Math.PI * f) * 4.1; var d = Math.atan2(fly.x1 - fly.x0, fly.y1 - fly.y0); h.ry = d; g.rotation.x = f * 6.283; A[0].rotation.z = -1.5; A[1].rotation.z = 1.5; Le[0].rotation.x = Le[1].rotation.x = -0.9 * Math.sin(Math.PI * f);
        var c = i ? ["#8fe9ff", "#d8faff"] : ["#ffcf6a", "#ff7a2c"]; for (var k = 0; k < 3; k++) fx.t(h.x + fx.r(-0.3, 0.3), h.y + 0.8 + fx.r(-0.3, 0.3), h.z + fx.r(-0.3, 0.3), 0, 0.2, 0, 0.7, 0.75, c[k % 2], 0, 0, true, 0.1);
      } else if (a) {
        a.t += dt; var p = Math.min(1, a.t / a.d), e = Math.sin(Math.PI * p);
        if (h.zu !== undefined && a.k !== "tanz") h.ry = h.zu;
        if (a.k === "zauber") { var z = p < 0.3 ? sm(p / 0.3) : 1 - sm((p - 0.55) / 0.45); A[0].rotation.x = A[1].rotation.x = -1.65 * z; A[0].rotation.z = 0.25 * z; A[1].rotation.z = -0.25 * z; R.rotation.x = p < 0.2 ? -0.2 * e : 0.24 * z; }
        else if (a.k === "zug") { A[1].rotation.x = -2.1 * e; R.rotation.y = 0.35 * e; R.rotation.x = 0.2 * e; }
        else if (a.k === "schlag") { var w = p < 0.4 ? sm(p / 0.4) : 1 - sm((p - 0.4) / 0.25); A[0].rotation.x = A[1].rotation.x = -2.9 * w - 0.4 * e; R.rotation.x = p < 0.4 ? -0.25 * w : 0.35 * (1 - p); }
        else if (a.k === "werfen") { var v = p < 0.3 ? p / 0.3 : 1; if (p < 0.3) { R.scale.y = 1 - 0.22 * v; A[0].rotation.x = A[1].rotation.x = -0.9 * v; } else { var n = sm((p - 0.3) / 0.12) * (1 - sm((p - 0.75) / 0.25)); A[0].rotation.x = A[1].rotation.x = -3 * n; R.scale.y = 1 + 0.08 * n; h.y = 0.35 * Math.sin(Math.PI * Math.min(1, (p - 0.3) / 0.5)); } }
        else if (a.k === "five") { var j = Math.sin(Math.PI * Math.min(1, p * 1.5)); h.y = 0.85 * j; var arm = i ? 0 : 1; A[arm].rotation.x = -2.6 * sm(p * 4) * (1 - sm((p - 0.75) * 4)); R.rotation.z = (i ? 1 : -1) * 0.12 * e; }
        else if (a.k === "land") { var qk = Math.exp(-p * 5) * Math.cos(p * 16); R.scale.set(1 + 0.28 * qk, 1 - 0.36 * qk, 1 + 0.28 * qk); A[0].rotation.z = -1.2 * (1 - p); A[1].rotation.z = 1.2 * (1 - p); }
        else if (a.k === "jubel") { h.y = Math.abs(Math.sin(p * 12.6)) * 0.5; A[0].rotation.x = A[1].rotation.x = -2.8; A[0].rotation.z = -0.35 * Math.sin(p * 25); A[1].rotation.z = 0.35 * Math.sin(p * 25); }
        else if (a.k === "kanal") { A[0].rotation.x = A[1].rotation.x = -1.5 - 0.15 * Math.sin(zeit * 20); R.rotation.x = 0.22; h.y = 0.15 * e; }
        else if (a.k === "weg") { g.scale.setScalar(0.98 * Math.max(0.01, p < 0.5 ? 1 - p * 2 : p * 2 - 1)); h.ry += dt * 18; }
        else if (a.k === "staunen") { A[0].rotation.x = A[1].rotation.x = -2.2 * e; R.rotation.x = -0.25 * e; }
        else if (a.k === "winken") { A[1].rotation.x = -2.7 * sm(p * 5) * (1 - sm((p - 0.8) * 5)); A[1].rotation.z = 0.45 * Math.sin(p * 24); }
        else if (a.k === "tanz") { var b = a.t * 4.2; h.y = Math.abs(Math.sin(b)) * 0.55; h.ry += dt * 5 * (i ? -1 : 1); A[0].rotation.x = -2.6 + Math.sin(b) * 0.5; A[1].rotation.x = -2.6 - Math.sin(b) * 0.5; R.rotation.z = Math.sin(b) * 0.18; }
        if (p >= 1) { h.an = null; h.zu = undefined; }
      } else if (!mov) {
        h.idle += dt; if (h.idle > 7 && !ruhig) { h.idle = 0; var nah = Math.hypot(o.x - h.x, o.z - h.z) < 14; B.anim(i, nah ? "winken" : "staunen", 1.7, nah ? o : null); }
      }
      if (mov) { h.idle = 0; h.weg += dt * h.sp; if (h.weg > 0.75) { h.weg = 0; spur(i, h); } }
      if (h.hut && !ruhig && h.hut.children.length < 3) h.hut.rotation.y = zeit;
    }

    /* ---------- Welt bauen ---------- */
    function P(x, y, h) { return new T.Vector3(x * U, h || 0, y * U); }
    B.punkt = P;
    function mesh(geo, mat, x, y, z, par) { var m = new T.Mesh(geo, mat); m.position.set(x || 0, y || 0, z || 0); m.castShadow = m.receiveShadow = !mat.transparent; (par || welt).add(m); return m; }
    var Box = T.BoxGeometry, Cyl = T.CylinderGeometry;
    function zeichen(ch, col) { /* Symboltafel eines Kanals */
      var c = document.createElement("canvas"); c.width = c.height = 64; var g = c.getContext("2d"), k = L.kanal[ch] || 0; g.strokeStyle = g.fillStyle = "#fff"; g.lineWidth = 6; g.beginPath();
      if (k % 6 === 0) g.arc(32, 32, 19, 0, 7); else if (k % 6 === 1) { g.moveTo(32, 10); g.lineTo(54, 50); g.lineTo(10, 50); g.closePath(); } else if (k % 6 === 2) g.rect(14, 14, 36, 36); else if (k % 6 === 3) { g.moveTo(32, 8); g.lineTo(56, 32); g.lineTo(32, 56); g.lineTo(8, 32); g.closePath(); } else if (k % 6 === 4) { g.moveTo(12, 12); g.lineTo(52, 52); g.moveTo(52, 12); g.lineTo(12, 52); } else { g.moveTo(8, 24); g.lineTo(32, 46); g.lineTo(56, 24); }
      g.stroke(); return new T.MeshBasicMaterial({ map: new T.CanvasTexture(c), color: col, transparent: true, depthWrite: false, blending: T.AdditiveBlending });
    }
    /* Wächter aus demselben Stein wie Ember und Aqua */
    function waechter(art, v) {
      var g = new T.Group(), k, i, m, gold = new T.MeshStandardMaterial({ color: "#e2b65c", roughness: 0.4, metalness: 0.3, emissive: "#5a3a08", emissiveIntensity: 0.5 });
      if (art === "kugel") {
        var stein = lam("#6f83ad"); mesh(new T.SphereGeometry(0.82, 18, 12), stein, 0, 1.5, 0, g); mesh(new T.SphereGeometry(0.6, 18, 12), lam("#101a34"), 0, 1.66, 0.3, g);
        v.iris = mesh(new T.SphereGeometry(0.3, 14, 10), new T.MeshBasicMaterial({ color: "#ff5a3c" }), 0, 1.85, 0.66, g); v.ringe = [];
        for (k = 0; k < 2; k++) { m = new T.Group(); m.position.y = 1.5; g.add(m); mesh(new T.TorusGeometry(1.12 + k * 0.22, 0.06, 8, 40), gold, 0, 0, 0, m); for (i = 0; i < 4; i++) mesh(new Box(0.2, 0.2, 0.2), stein, Math.cos(i * 1.571) * (1.12 + k * 0.22), Math.sin(i * 1.571) * (1.12 + k * 0.22), 0, m); m.rotation.x = 1.2 - k * 0.7; v.ringe.push(m); }
        return g;
      }
      var gross = art === "seraph", f = root.TempleHeroes.create(T, { water: gross, color: gross ? 0xffd76a : 0xff5a1f }); v.riese = f; f.scale.setScalar(gross ? 1.55 : 1.75); g.add(f);
      f.traverse(function (o) { if (o.isMesh && o.material.vertexColors && o.material.isMeshLambertMaterial) { o.material.color.set(gross ? "#ffdf9e" : "#8f6f6c"); o.castShadow = true; } });
      var R = f.userData.templeHero.rig;
      [-1, 1].forEach(function (s) { /* strenger Blick statt Lächeln */ mesh(new Box(0.25, 0.17, 0.05), new T.MeshBasicMaterial({ color: "#0a1014" }), s * 0.162, 1.447, 0.44, R); m = mesh(new Box(0.21, 0.065, 0.03), new T.MeshBasicMaterial({ color: gross ? "#fff0a0" : "#ff8a2c" }), s * 0.162, 1.447, 0.475, R); m.rotation.z = s * 0.38; });
      if (gross) {
        v.fluegel = [-1, 1].map(function (s) { var w = new T.Group(); w.position.set(s * 0.26, 1.2, -0.3); R.add(w); for (k = 0; k < 5; k++) { var fe = new T.Group(); fe.rotation.z = -s * (0.5 + k * 0.3); w.add(fe); mesh(new Box(0.24, 1.35 - k * 0.15, 0.09), k % 2 ? gold : lam("#f6ead0"), 0, 0.72 - k * 0.07, -k * 0.035, fe); m = mesh(new T.ConeGeometry(0.15, 0.24, 4), gold, 0, 1.5 - k * 0.145, -k * 0.035, fe); m.rotation.y = 0.785; m.scale.z = 0.4; } return w; });
        m = mesh(new T.TorusGeometry(0.44, 0.045, 8, 36), new T.MeshBasicMaterial({ color: "#ffe9a0" }), 0, 2.25, -0.05, R); m.rotation.x = 1.35; m = schein("#ffd97a", 1.7, 0.4); m.position.set(0, 2.25, -0.05); R.add(m);
      } else {
        var fels = lam("#4a3836"), lava = lam("#ff7a2a", "#ff4a10", 1);
        [-1, 1].forEach(function (s) { m = mesh(new T.ConeGeometry(0.13, 0.55, 5), fels, s * 0.36, 1.95, 0, R); m.rotation.z = -s * 0.5; m = mesh(new T.IcosahedronGeometry(0.34, 0), fels, s * 0.55, 1.28, 0, R); mesh(new T.OctahedronGeometry(0.13), lava, s * 0.6, 1.52, 0.12, R); });
        for (k = 0; k < 4; k++) { m = mesh(new T.OctahedronGeometry(0.12), lava, (k - 1.5) * 0.17, 1.22 + (k % 2) * 0.16, -0.33, R); m.scale.y = 1.7; }
      }
      return g;
    }
    function farbe(ch) { return KANAL[(L.kanal[ch] || 0) % KANAL.length]; }
    function objekt(o) {
      var g = new T.Group(), v = { o: o, g: g, a: 0, z: 0 }, x, k, m, col = o.ch ? farbe(o.ch) : "#fff", t = o.t; g.position.copy(P(o.x, o.y)); welt.add(g); objs[o.k] = v;
      var stein = lam(look.kante), dunkel = lam("#3a3f46"), gold = new T.MeshStandardMaterial({ color: "#dcb469", roughness: 0.38, metalness: 0.4 });
      function tafel(y, s, flach, z) { if (!o.ch) return; m = new T.Mesh(new T.PlaneGeometry(s, s), zeichen(o.ch, col)); m.position.set(0, y, z || 0); if (flach) m.rotation.x = -Math.PI / 2; g.add(m); return m; }
      if (t === "plate" || t === "seal") {
        v.top = mesh(t === "plate" ? new Box(U * 0.8, 0.16, U * 0.8) : new Cyl(U * 0.42, U * 0.46, 0.16, 28), lam(o.who === undefined ? "#d9cfae" : o.who ? "#8ecbe0" : "#e8a878", col, 0.12), 0, 0.09, 0, g); v.rand = mesh(t === "plate" ? new Box(U * 0.94, 0.06, U * 0.94) : new Cyl(U * 0.5, U * 0.5, 0.06, 28), dunkel, 0, 0.02, 0, g);
        v.sym = tafel(0.18, 0.95, true); v.licht = schein(col, 2.6, 0); v.licht.position.y = 0.5; g.add(v.licht);
      } else if (t === "door") {
        v.dx = g; v.blatt = new T.Group(); g.add(v.blatt); mesh(new Box(U * 0.98, 1.9, U * 0.62), lam(o.inv ? "#4a4560" : look.wand, col, 0.08), 0, 0.95, 0, v.blatt).material.map = TX.rune; mesh(new Box(U, 0.16, U * 0.7), gold, 0, 1.9, 0, v.blatt);
        for (k = -1; k < 2; k += 2) { x = new T.Mesh(new T.PlaneGeometry(1.05, 1.05), zeichen((o.need || o.any)[0], farbe((o.need || o.any)[0]))); x.position.set(0, 1.05, k * U * 0.33); if (k < 0) x.rotation.y = Math.PI; v.blatt.add(x); }
        x = new T.Mesh(new T.PlaneGeometry(0.95, 0.95), zeichen((o.need || o.any)[0], farbe((o.need || o.any)[0]))); x.rotation.x = -Math.PI / 2; x.position.y = 2.0; v.blatt.add(x);
        (o.need || o.any).slice(1).forEach(function (c, n) { var y = new T.Mesh(new T.PlaneGeometry(0.45, 0.45), zeichen(c, farbe(c))); y.rotation.x = -Math.PI / 2; y.position.set(0.42 * (n % 2 ? -1 : 1), 2.01, 0.24 * (n < 2 ? 1 : -1)); v.blatt.add(y); });
      } else if (t === "bridge") { for (k = 0, v.planken = []; k < 3; k++) { m = mesh(new Box(U * 0.98, 0.18, U * 0.3), lam("#d8c89a", "#a8842c", 0.25), 0, 0, (k - 1) * U * 0.33, g); v.planken.push(m); } v.a = st.open[o.k] ? 1 : 0; }
      else if (t === "lever" || t === "timer" || t === "duo") {
        mesh(new Cyl(0.42, 0.55, 0.75, 8), stein, 0, 0.37, 0, g); mesh(new Cyl(0.5, 0.46, 0.12, 8), gold, 0, 0.8, 0, g);
        if (t === "lever" || t === "duo") { v.hebel = new T.Group(); v.hebel.position.y = 0.85; g.add(v.hebel); mesh(new Cyl(0.05, 0.06, 0.85, 6), gold, 0, 0.42, 0, v.hebel); mesh(new T.SphereGeometry(0.16, 12, 8), lam(col, col, 0.8), 0, 0.88, 0, v.hebel); }
        if (t === "duo") { /* Doppelhebel: zweiter, gespiegelter Hebel plus Verbindungsring – man sieht: hier braucht es zwei */
          v.hebel2 = new T.Group(); v.hebel2.position.y = 0.85; v.hebel2.position.x = 0.34; g.add(v.hebel2); mesh(new Cyl(0.05, 0.06, 0.85, 6), gold, 0, 0.42, 0, v.hebel2); mesh(new T.SphereGeometry(0.16, 12, 8), lam(col, col, 0.8), 0, 0.88, 0, v.hebel2); v.hebel.position.x = -0.34;
          var rg = mesh(new T.TorusGeometry(0.52, 0.045, 8, 32), lam(col, col, 0.55), 0, 0.86, 0, g); rg.rotation.x = Math.PI / 2; v.ring2 = rg;
        }
        else if (t === "timer") { v.uhr = mesh(new T.OctahedronGeometry(0.34), lam(col, col, 0.7), 0, 1.35, 0, g); v.bogen = new T.Mesh(new T.RingGeometry(0.62, 0.78, 40, 1, 0, 6.283), glow(col, 0.95)); v.bogen.rotation.x = -Math.PI / 2; v.bogen.position.y = 1.35; g.add(v.bogen); }
        v.sym = tafel(0.4, 0.55, false, 0.5);
      } else if (t === "gong") {
        for (k = -1; k < 2; k += 2) mesh(new Cyl(0.07, 0.09, 2, 6), stein, k * 0.68, 1, 0, g); mesh(new Box(1.65, 0.14, 0.18), gold, 0, 2, 0, g);
        v.gong = new T.Group(); v.gong.position.y = 1.95; g.add(v.gong); m = mesh(new Cyl(0.56, 0.56, 0.08, 28), new T.MeshStandardMaterial({ color: "#e8b75a", metalness: 0.45, roughness: 0.3, emissive: col, emissiveIntensity: 0.1 }), 0, -0.78, 0, v.gong); m.rotation.x = Math.PI / 2; v.top = m; x = mesh(new T.SphereGeometry(0.17, 12, 8), gold, 0, -0.78, 0.05, v.gong); x.scale.z = 0.5;
      } else if (t === "kessel") {
        m = mesh(new T.SphereGeometry(0.68, 20, 12, 0, 6.283, 1.2, 1.94), lam("#2f3238", "#ff6a1f", 0), 0, 0.72, 0, g); m.material.side = T.DoubleSide; v.top = m; m = mesh(new T.TorusGeometry(0.64, 0.08, 8, 28), gold, 0, 0.96, 0, g); m.rotation.x = Math.PI / 2; v.nass = mesh(new T.CircleGeometry(0.6, 24), mWasser, 0, 0.55, 0, g); v.nass.rotation.x = -Math.PI / 2; v.nass.visible = false; for (k = 0; k < 3; k++) mesh(new Cyl(0.06, 0.04, 0.4, 5), dunkel, Math.cos(k * 2.1) * 0.45, 0.15, Math.sin(k * 2.1) * 0.45, g); v.sym = tafel(1.75, 0.6);
      } else if (t === "altar") {
        mesh(new Box(1.1, 0.3, 1.1), stein, 0, 0.15, 0, g); mesh(new Cyl(0.32, 0.42, 0.8, 8), stein, 0, 0.65, 0, g); mesh(new Cyl(0.62, 0.36, 0.28, 16), gold, 0, 1.15, 0, g); col = o.who ? WASSER : FEUER; v.kern = mesh(new T.OctahedronGeometry(0.24), lam(col, col, 0.35), 0, 1.6, 0, g); v.licht = schein(col, 3, 0.12); v.licht.position.y = 1.6; g.add(v.licht);
      } else if (t === "light") { mesh(new Cyl(0.5, 0.65, 1.3, 8), stein, 0, 0.65, 0, g); m = mesh(new T.SphereGeometry(0.34, 16, 12), new T.MeshBasicMaterial({ color: "#fffbe0" }), o.dir[0] * 0.3, 0.95, o.dir[1] * 0.3, g); m.castShadow = false; m = schein("#fff2b0", 2.6, 0.75); m.position.set(o.dir[0] * 0.5, 0.95, o.dir[1] * 0.5); g.add(m); }
      else if (t === "crystal") { v.k = new T.Group(); g.add(v.k); for (k = 0; k < 5; k++) { m = mesh(new T.OctahedronGeometry(0.3), new T.MeshStandardMaterial({ color: col, emissive: col, emissiveIntensity: 0.08, roughness: 0.25 }), k ? Math.cos(k * 1.57) * 0.34 : 0, k ? 0.42 : 0.85, k ? Math.sin(k * 1.57) * 0.34 : 0, v.k); m.scale.set(0.8, k ? 1.6 : 2.7, 0.8); m.rotation.z = k ? Math.cos(k * 1.57) * -0.4 : 0; } v.licht = schein(col, 4, 0); v.licht.position.y = 1; g.add(v.licht); v.sym = tafel(0.08, 1.5, true); }
      else if (t === "mirror") { mesh(new Cyl(0.5, 0.58, 0.3, 12), stein, 0, 0.15, 0, g); v.sp = new T.Group(); g.add(v.sp); mesh(new Box(1.75, 1.35, 0.14), gold, 0, 1, 0, v.sp); mesh(new Box(1.5, 1.12, 0.18), new T.MeshStandardMaterial({ color: "#d8f2ff", metalness: 0.25, roughness: 0.12, emissive: "#4c8aa8", emissiveIntensity: 0.55 }), 0, 1, 0, v.sp); v.a = st.mir[o.k] ? -Math.PI / 4 : Math.PI / 4; v.sp.rotation.y = v.a; }
      else if (t === "grate") { x = L.at[(o.y) * L.w + o.x - 1] && 0; for (k = 0; k < 4; k++) mesh(new Cyl(0.05, 0.05, 1.5, 6), dunkel, (k - 1.5) * 0.4, 0.75, 0, g); mesh(new Box(U, 0.1, 0.14), gold, 0, 1.5, 0, g); mesh(new Box(U, 0.12, 0.3), gold, 0, 0.06, 0, g); if (L.base[o.y * L.w + o.x - 1] !== "#" || L.base[o.y * L.w + o.x + 1] !== "#") g.rotation.y = Math.PI / 2; }
      else if (t === "vines") { v.teile = []; for (k = 0; k < 11; k++) { m = mesh(new T.ConeGeometry(0.17, 1.2 + (k % 3) * 0.35, 5), lam(["#4f8f3a", "#3d7a34", "#6fae4a"][k % 3]), Math.cos(k * 2.4) * 0.12 * (k % 6), 0.6, Math.sin(k * 2.4) * 0.12 * (k % 6), g); m.rotation.set(Math.sin(k * 3) * 0.4, k, Math.cos(k * 2) * 0.4); v.teile.push(m); } for (k = 0; k < 3; k++) { m = mesh(new T.SphereGeometry(0.11, 8, 6), lam("#ff8fb0", "#a02050", 0.3), Math.cos(k * 2) * 0.4, 0.9 + k * 0.2, Math.sin(k * 2) * 0.4, g); v.teile.push(m); } }
      else if (t === "ice") { m = mesh(new Box(U * 0.94, 1.5, U * 0.94), new T.MeshStandardMaterial({ color: "#bfeaff", transparent: true, opacity: 0.72, roughness: 0.08, emissive: "#3b8fc0", emissiveIntensity: 0.35 }), 0, 0.75, 0, g); for (k = 0; k < 4; k++) { x = mesh(new T.OctahedronGeometry(0.25), lam("#e8faff", "#7fd0ff", 0.4), (k % 2 - 0.5) * 0.9, 1.45, (k > 1 ? 0.45 : -0.45), g); x.scale.y = 1.7; } }
      else if (t === "crust") { m = mesh(new T.IcosahedronGeometry(0.85, 0), lam("#40201a", "#ff4a10", 0.9), 0, 0.55, 0, g); m.scale.y = 0.95; for (k = 0; k < 4; k++) { x = mesh(new T.IcosahedronGeometry(0.33, 0), lam("#2c1614", "#ff7a20", 0.7), Math.cos(k * 1.7) * 0.6, 0.25, Math.sin(k * 1.7) * 0.6, g); } v.licht = schein("#ff6a20", 3, 0.5); v.licht.position.y = 0.8; g.add(v.licht); }
      else if (t === "shade") { m = new T.Mesh(new T.CircleGeometry(U * 0.47, 32), new T.MeshBasicMaterial({ color: "#120820", transparent: true, opacity: 0.85 })); m.rotation.x = -Math.PI / 2; m.position.y = 0.03; g.add(m); m = new T.Mesh(new T.RingGeometry(U * 0.4, U * 0.48, 40), glow("#a56bff", 0.9)); m.rotation.x = -Math.PI / 2; m.position.y = 0.045; g.add(m); v.ring = m; }
      else if (t === "pad") { mesh(new Cyl(0.78, 0.82, 0.12, 28), gold, 0, 0.05, 0, g); v.pf = []; for (k = 0; k < 3; k++) { var sh = new T.Shape(); sh.moveTo(-0.3, -0.16); sh.lineTo(0, 0.12); sh.lineTo(0.3, -0.16); sh.lineTo(0.3, 0.02); sh.lineTo(0, 0.3); sh.lineTo(-0.3, 0.02); m = new T.Mesh(new T.ShapeGeometry(sh), glow("#ffe08a", 0.9)); x = new T.Group(); m.rotation.x = -Math.PI / 2; m.position.z = 0.42 - k * 0.36; m.position.y = 0.13; x.add(m); x.rotation.y = Math.atan2(-o.dir[0], -o.dir[1]); g.add(x); v.pf.push(m); }
        v.ziel = new T.Mesh(new T.RingGeometry(0.42, 0.62, 32), glow("#ffe08a", 0.6)); v.ziel.rotation.x = -Math.PI / 2; v.ziel.position.set(o.dir[0] * o.n * U, 0.06, o.dir[1] * o.n * U); g.add(v.ziel); }
      else if (t === "seed") { m = mesh(new Cyl(0.5, 0.36, 0.55, 10), lam("#b5683f"), 0, 0.27, 0, g); mesh(new T.SphereGeometry(0.4, 12, 6), lam("#4a3426"), 0, 0.5, 0, g).scale.y = 0.4; v.keim = mesh(new T.ConeGeometry(0.14, 0.6, 6), lam("#7fd86a", "#2a7a20", 0.4), 0, 0.9, 0, g); v.blatt = o.tiles.map(function (q, n) { var b = new T.Group(); b.position.copy(P(q[0], q[1], -0.08)); welt.add(b); for (var j = 0; j < 5; j++) { var f = mesh(new T.SphereGeometry(0.62, 10, 6), lam(["#5fae4a", "#4c9a40", "#7cc45c"][(j + n) % 3]), (j % 2 - 0.5) * 0.75, 0, (j > 1 ? 0.42 : -0.42) * (j < 4 ? 1 : 0), b); f.scale.set(1, 0.16, 0.8); f.rotation.y = j; } b.scale.setScalar(0.001); return b; }); }
      else if (t === "exit") { col = o.who ? WASSER : FEUER; mesh(new Cyl(0.8, 0.84, 0.08, 32), gold, 0, 0.03, 0, g); v.tor = new T.Mesh(new T.CircleGeometry(0.76, 40), mTor.clone()); v.tor.material.uniforms = { t: uni.t, c1: { value: new T.Color(col) }, c2: { value: new T.Color("#fff") } }; v.tor.rotation.x = -Math.PI / 2; v.tor.position.y = 0.09; g.add(v.tor); v.saeule = new T.Mesh(new Cyl(0.7, 0.76, 2.6, 28, 1, true), glow(col, 0.1)); v.saeule.position.y = 1.3; g.add(v.saeule); }
      else if (t === "shard") { v.k = mesh(new T.OctahedronGeometry(0.27), new T.MeshStandardMaterial({ color: "#fff1b8", emissive: "#ffc14a", emissiveIntensity: 0.9, roughness: 0.2 }), 0, 0.8, 0, g); v.k.scale.y = 1.5; v.licht = schein("#ffd978", 1.9, 0.55); v.licht.position.y = 0.8; g.add(v.licht); }
      else if (t === "eye") {
        v.boss = new T.Group(); g.add(v.boss); mesh(new Cyl(0.8, 0.95, 0.35, 10), stein, 0, 0.17, 0, g); var art = L.def.boss || "kugel", bo = BOSS[art], w = welt;
        if (!bo) v.boss.add(v.basis = waechter(art, v)); else lade(bo[0], bo[0] === "mn_ghost").then(function (gl) { if (welt !== w) return; var c = stelle(bo[0] === "mn_ghost" ? gl.scene : gl.scene.clone(true), bo[1], 2.9); v.boss.add(c); v.basis = c; }, function () { v.basis = mesh(new T.IcosahedronGeometry(0.9, 1), lam("#6a4a8a", "#ff3030", 0.3), 0, 1.4, 0, v.boss); });
        v.auge = schein("#ff4a3c", 1.5, 0.9); v.auge.position.y = 1.5; g.add(v.auge);
        var pg = new T.PlaneGeometry(1, 0.78 * U); pg.rotateX(-Math.PI / 2); pg.translate(0.5, 0, 0); v.blick = new T.Mesh(pg, mBlick.clone()); v.blick.material.uniforms = { t: uni.t, c1: { value: new T.Color("#ff4a3c") }, c2: { value: new T.Color(1, 1, 1) } }; v.blick.position.y = 0.09; v.blick.renderOrder = 2; g.add(v.blick); v.n = L.eyes.indexOf(o); v.f = new T.Color();
        x = new T.Mesh(new T.RingGeometry(o.r * U - 0.05, o.r * U + 0.02, 64), glow("#ff6a5c", 0.18)); x.rotation.x = -Math.PI / 2; x.position.y = 0.05; g.add(x); v.kreis = x;
      }
      if (v.sym) v.sym.renderOrder = 3;
      return v;
    }
    var dummy = new T.Object3D(), stGeister = [], stBloecke = [], stStrahl = [], stDeko = [], fackeln = [], fuell = {};
    B.lade = function (l, zustand, weltNr, menue) {
      if (welt) { scene.remove(welt); welt.traverse(function (o) { if (o.geometry && !o.userData.teil) o.geometry.dispose(); }); }
      L = l; st = zustand; objs = []; stGeister = []; stBloecke = []; stStrahl = []; fackeln = []; fuell = {}; fx.leer(); look = LOOK[weltNr - 1]; welt = new T.Group(); scene.add(welt);
      if (!L.kanal) { L.kanal = {}; var kn = 0; L.objs.forEach(function (o) { if (o.ch && o.t !== "altar" && L.kanal[o.ch] === undefined) L.kanal[o.ch] = kn++; }); }
      var nebel = new T.Color(look.tief).lerp(new T.Color(look.nebel), 0.28); scene.background = nebel; scene.fog.color = nebel; hemi.color.set(look.himmel); hemi.groundColor.set(look.tief).lerp(new T.Color(look.nebel), 0.35); sun.color.set(look.sonne);
      mTief.uniforms.c1.value.set(look.nebel); mTief.uniforms.c2.value.set(look.tief); mTief.uniforms.c3.value.copy(nebel); mStrahl.uniforms.c1.value.set("#fff0b8");
      var tief = new T.Mesh(new T.PlaneGeometry(420, 400), mTief); tief.rotation.x = -Math.PI / 2; tief.position.set(L.w * U / 2, -7, L.h * U / 2); tief.renderOrder = -1; welt.add(tief);
      /* Boden, Wände, Flüssigkeit als Instanzen, die beim Start aus der Tiefe steigen */
      var bo = [], wa = [], la = [], ws = [], x, y, n, c;
      function nah(x, y) { for (var dy = -1; dy < 2; dy++) for (var dx = -1; dx < 2; dx++) { var X = x + dx, Y = y + dy; if (X < 0 || Y < 0 || X >= L.w || Y >= L.h) continue; var q = L.base[Y * L.w + X]; if (q !== "#" && q !== " ") return true; if (q === " " && L.at[Y * L.w + X]) return true; } return false; }
      for (y = 0; y < L.h; y++) for (x = 0; x < L.w; x++) { c = L.base[y * L.w + x]; if (c === "." || c === "O") bo.push([x, y]); else if (c === "L") la.push([x, y]); else if (c === "W") ws.push([x, y]); else if (c === "#" && nah(x, y)) wa.push([x, y]); }
      tiles = [];
      function inst(liste, geo, mat, h, bunt) { if (!liste.length) return; var m = new T.InstancedMesh(geo, mat, liste.length), k = new T.Color(); liste.forEach(function (q, i) { var r = Math.sin(q[0] * 12.9898 + q[1] * 78.233) * 43758.5453; r -= Math.floor(r); var s = L.start[0], d = Math.min(Math.hypot(q[0] - s[0], q[1] - s[1]), Math.hypot(q[0] - L.start[1][0], q[1] - L.start[1][1])); tiles.push({ m: m, i: i, x: q[0] * U, z: q[1] * U, y: h + (bunt === 1 ? (r - 0.5) * 0.03 : 0), d: d * 0.045 + r * 0.12 }); if (bunt) { k.set(bunt === 1 ? look.boden[r * 3 | 0] : look.wand); k.multiplyScalar(bunt === 1 ? 0.93 + r * 0.12 : 0.86 + r * 0.3); m.setColorAt(i, k); } }); m.castShadow = bunt === 2; m.receiveShadow = true; m.frustumCulled = false; welt.add(m); return m; }
      inst(bo, new Box(U * 0.99, 1.6, U * 0.99), new T.MeshStandardMaterial({ map: TX.boden, roughness: 0.9 }), -0.8, 1);
      /* Mauern, die von der Kamera aus vor einem Feld stehen, sind niedrig: nichts Wichtiges verschwindet dahinter */
      function flach(q) { var n = q[1] > 0 ? (q[1] - 1) * L.w + q[0] : -1; return n >= 0 && L.base[n] !== "#" && (L.base[n] !== " " || !!L.at[n]); }
      var hochW = wa.filter(function (q) { return !flach(q); }), tiefW = wa.filter(flach), mW = new T.MeshStandardMaterial({ map: TX.wand, roughness: 0.92 }), mK = new T.MeshStandardMaterial({ color: new T.Color(look.kante).multiplyScalar(0.86), map: TX.boden, roughness: 0.85 });
      inst(hochW, new Box(U, 2.7, U), mW, -0.3, 2); inst(hochW, new Box(U * 1.05, 0.16, U * 1.05), mK, 1.1, 0);
      inst(tiefW, new Box(U, 1.75, U), mW, -0.675, 2); inst(tiefW, new Box(U * 1.05, 0.16, U * 1.05), mK, 0.28, 0);
      inst(la, new Box(U, 1.2, U), mLava, -0.86, 0); inst(ws, new Box(U, 1.2, U), mWasser, -0.84, 0);
      auf = menue || ruhig ? 1 : 0; hebe(menue || ruhig ? 9 : 0);
      B.deko = new T.Group(); welt.add(B.deko);
      L.objs.forEach(objekt);
      /* Säulen, Fackeln, Verzierung auf den Mauern */
      for (y = 0; y < L.h; y++) for (x = 0; x < L.w; x++) if (L.base[y * L.w + x] === "O") { c = new T.Group(); c.position.copy(P(x, y)); B.deko.add(c); modell(c, look.saeule, 2.7, 1.5); }
      var saat = L.def.id.charCodeAt(0) * 7 + L.def.id.charCodeAt(2) * 13; function rn() { saat = (saat * 16807 + 11) % 2147483647; return saat / 2147483647; } rn(); rn();
      var letzte = [];
      wa.forEach(function (q) {
        var s = q[1] + 1 < L.h ? L.base[(q[1] + 1) * L.w + q[0]] : "#", w = rn(); if (letzte.some(function (p) { return Math.abs(p[0] - q[0]) + Math.abs(p[1] - q[1]) < 4; })) return;
        if (w < 0.42 && fackeln.length < (klein ? 7 : 12)) { letzte.push(q); c = new T.Group(); c.position.copy(P(q[0], q[1], flach(q) ? 0.36 : 1.18)); B.deko.add(c); mesh(new Cyl(0.2, 0.3, 0.5, 6), lam("#4a3a2c"), 0, 0.25, 0, c); mesh(new Cyl(0.32, 0.16, 0.22, 8), new T.MeshStandardMaterial({ color: "#caa050", metalness: 0.4, roughness: 0.4 }), 0, 0.58, 0, c); var li = schein(look.glut, 3.2, 0.55); li.position.y = 0.95; c.add(li); fackeln.push({ p: P(q[0], q[1], flach(q) ? 1.03 : 1.85), l: li }); }
        else if (w < 0.8 && !flach(q)) { letzte.push(q); c = new T.Group(); c.position.copy(P(q[0], q[1], flach(q) ? 0.36 : 1.18)); B.deko.add(c); modell(c, look.deko[rn() * look.deko.length | 0], 0.9 + rn() * 0.75, 1.5, rn() * 6.28); }
      });
      /* schwebende Felsen und Ruinen um den Tempel */
      for (n = 0; n < (klein ? 7 : 13); n++) { var w = n / 13 * 6.283 * (klein ? 13 / 7 : 1) + rn(), rx = L.w * U / 2 + Math.cos(w) * (L.w * U / 2 + 7 + rn() * 9), rz = L.h * U / 2 + Math.sin(w) * (L.h * U / 2 + 7 + rn() * 8); c = new T.Group(); c.position.set(rx, -3.5 - rn() * 2.4, rz); welt.add(c); var fels = mesh(new T.IcosahedronGeometry(1.4 + rn() * 1.8, 0), lam(look.wand), 0, 0, 0, c); fels.scale.set(1.2, 0.75, 1); fels.castShadow = false; fels.rotation.y = rn() * 6; modell(c, n % 3 ? look.deko[n % look.deko.length] : look.saeule, 1.6 + rn() * 2, 3, rn() * 6); c.children[0].position.y = -0.8; stGeister.push({ schweb: c, y: c.position.y, f: rn() * 6 }); }
      /* Steine */
      st.blocks.forEach(function (b, i) { c = new T.Group(); var m = mesh(new Box(U * 0.86, 1.25, U * 0.86), new T.MeshStandardMaterial({ color: "#c2b08a", map: TX.rune, roughness: 0.85 }), 0, 0.63, 0, c); mesh(new Box(U * 0.9, 0.14, U * 0.9), lam("#8d7748"), 0, 0.1, 0, c); mesh(new Box(U * 0.9, 0.14, U * 0.9), lam("#8d7748"), 0, 1.18, 0, c); welt.add(c); stBloecke[i] = { g: c, m: m, x: b ? b[0] * U : 0, z: b ? b[1] * U : 0, y: 0 }; if (b) c.position.copy(P(b[0], b[1])); else c.visible = false; });
      /* Geister */
      L.patrols.forEach(function (p) { c = new T.Group(); welt.add(c); var o = { p: p, g: c, a: 1 }; stGeister.push(o); var li = schein("#9fd8ff", 3.2, 0.4); li.position.y = 1.1; c.add(li); o.l = li; var b = p.path[0], e = p.path[1], bahn = new T.Mesh(new T.PlaneGeometry(1.1, Math.hypot(e[0] - b[0], e[1] - b[1]) * U + 1.1), glow("#7fb8ff", 0.1)); bahn.rotation.set(-Math.PI / 2, 0, b[1] === e[1] ? Math.PI / 2 : 0); bahn.position.copy(P((b[0] + e[0]) / 2, (b[1] + e[1]) / 2, 0.05)); welt.add(bahn); var w = welt; lade("mn_ghost", true).then(function (gl) { if (w !== welt) return; var m = stelle(gl.scene, 1.75, 1.6); c.add(m); if (gl.animations.length) { o.mix = new T.AnimationMixer(gl.scene); o.mix.clipAction(gl.animations.find(function (a) { return /walk|fly|idle/i.test(a.name); }) || gl.animations[0]).play(); } }, function () {}); });
      held.forEach(function (h, i) { var s = st.h[i]; h.x = s.x * U; h.z = s.y * U; h.an = null; h.ry = 0; h.sp = 0; h.idle = i * 3; });
      kamera(0, true); ren.shadowMap.needsUpdate = true;
    };
    function hebe(z) { /* Kacheln steigen mit leichtem Überschwung auf */
      var ms = []; for (var i = 0; i < tiles.length; i++) { var q = tiles[i], p = Math.max(0, Math.min(1, (z - q.d) / 0.55)), e = p >= 1 ? 1 : 1 + 2.2 * Math.pow(p - 1, 3) + 1.2 * Math.pow(p - 1, 2); dummy.position.set(q.x, q.y - (1 - e) * 7, q.z); dummy.rotation.set((1 - p) * 0.6, 0, (1 - p) * 0.4); dummy.scale.setScalar(p <= 0 ? 0.001 : 1); dummy.updateMatrix(); q.m.setMatrixAt(q.i, dummy.matrix); if (ms.indexOf(q.m) < 0) ms.push(q.m); }
      ms.forEach(function (m) { m.instanceMatrix.needsUpdate = true; });
    }
    /* ---------- Kamera ---------- */
    var K = { x: 0, z: 0, d: 20, w: 0.98, dreh: 0, zoom: 1, mode: "spiel", t: 0 }; B.kamera = K; B.aktiv = 0;
    function kamera(dt, hart) {
      var a = held[B.aktiv], b = held[1 - B.aktiv], hoch = H > W, dist = Math.hypot(a.x - b.x, a.z - b.z), g = Math.min(0.42, 0.42 * Math.max(0, 1 - (dist - 9) / 14)), x = a.x + (b.x - a.x) * g, z = a.z + (b.z - a.z) * g, d = (hoch ? 25 : 21) + Math.min(5, dist * 0.22);
      if (a.g.userData.flug || b.g.userData.flug) d += 1.5;
      var hx = L.w * U / 2, hz = (L.h - 1) * U / 2;
      if (!hoch && W > 900) { /* breiter Schirm: möglichst den ganzen Raum zeigen */ var fw = Math.tan(cam.fov * Math.PI / 360); var soll = Math.max(L.w * U / (2 * fw * cam.aspect), L.h * U * 0.92 / (2 * fw)) + 3.5; d = Math.min(34, Math.max(17, soll)); var k = soll <= 34 ? 1 : 0.72; x += (hx - x) * k * 0.94; z += (hz + 0.9 - z) * k * 0.94; }
      else if (K.mode === "spiel") { /* am Handy folgen, aber nicht über den Rand hinaus ins Leere */
        var ht = Math.tan(cam.fov * Math.PI / 360) * d, hw = ht * cam.aspect * 0.8, hh = ht * 0.9, lw = L.w * U, lh = L.h * U;
        x = hw * 2 >= lw ? hx : Math.max(hw - 2, Math.min(lw - U - hw + 2, x)); z = hh * 2 >= lh ? hz + (hoch ? 1 : 0.8) : Math.max(hh - 3, Math.min(lh - U - hh + 3.5, z));
      }
      if (K.mode === "menue") { x = hx + Math.sin(zeit * 0.1) * 0.8 + (hoch ? 0 : K.vers || 0); z = hz + (hoch ? 2.6 : 0.4); d = hoch ? 17 : 14.5; if (hoch) { /* Handy: die zwei Figuren gross über dem Menü zeigen */ var nah = Math.hypot(a.x - b.x, a.z - b.z) < 4 ? 0.5 : 0; x = a.x + (b.x - a.x) * nah + Math.sin(zeit * 0.1) * 0.4; z = a.z + (b.z - a.z) * nah + 2.9; d = 11; } }
      if (K.mode === "sieg") { K.t += dt; x = (a.x + b.x) / 2; z = (a.z + b.z) / 2; d = (hoch ? 16 : 11) + Math.min(4, dist * 0.5); K.dreh += dt * 0.35; } else K.dreh *= Math.exp(-3 * dt);
      var f = hart ? 1 : 1 - Math.exp(-dt * (K.mode === "sieg" ? 2.2 : 6.5)); K.x += (x - K.x) * f; K.z += (z - K.z) * f; K.d += (d * K.zoom - K.d) * f;
      var w = K.mode === "sieg" ? 0.62 : K.mode === "menue" ? 0.6 : hoch ? 1.02 : 0.96; K.w = hart ? w : K.w + (w - K.w) * f; var sx = 0, sy = 0; if (fx.shake > 0) { sx = (Math.random() - 0.5) * fx.shake; sy = (Math.random() - 0.5) * fx.shake; }
      cam.position.set(K.x + Math.sin(K.dreh) * Math.cos(K.w) * K.d + sx, Math.sin(K.w) * K.d + sy, K.z + Math.cos(K.dreh) * Math.cos(K.w) * K.d); cam.lookAt(K.x + sx * 0.6, 0.6 + (K.mode === "sieg" ? 1.8 * sm(K.t - 0.4) : 0), K.z + (K.mode === "spiel" && hoch ? 1.2 : 0));
      var vs = K.mode === "sieg" ? sm((K.t - 1.6) / 0.9) : 0; K.vs = (K.vs || 0) + (vs - (K.vs || 0)) * f; if (K.vs > 0.002) cam.setViewOffset(W, H, W > 700 ? W * 0.17 * K.vs : 0, W > 700 ? 0 : H * 0.17 * K.vs, W, H); else if (cam.view && cam.view.enabled) cam.clearViewOffset();
      sun.position.set(K.x - 9, 22, K.z + 9); sun.target.position.set(K.x, 0, K.z);
    }
    B.groesse = function (w, h) { W = w; H = h; ren.setPixelRatio(PR); ren.setSize(w, h, false); cam.aspect = w / h; cam.fov = h > w ? 46 : 42; cam.updateProjectionMatrix(); fx.hoehe(h * PR * 0.9 / Math.tan(cam.fov * Math.PI / 360) / 2); };
    /* Bildschirmort einer Figur (für Sprechblasen und Namen) */
    var v3 = new T.Vector3(); B.schirm = function (i, hoch) { var h = held[i]; v3.set(h.x, h.y + (hoch || 2.1), h.z).project(cam); return { x: (v3.x + 1) / 2 * W, y: (1 - v3.y) / 2 * H, da: v3.z < 1 && Math.abs(v3.x) < 1.02 && Math.abs(v3.y) < 1.05 }; };

    /* ---------- Ereignisse aus dem Kern werden zu Animationen ---------- */
    B.ereignis = function (e) {
      var i = e.i, h = i === undefined ? null : held[i], o = h && held[1 - i], v = e.o !== undefined && typeof e.o === "number" ? objs[e.o] : null, p = e.x !== undefined ? P(e.x, e.y) : null, c = i ? WASSER : FEUER, hand = h && { x: h.x, y: h.y + 1, z: h.z }, k;
      switch (e.k) {
        case "wurf": var q = P(e.x1, e.y1); B.anim(i, "werfen", 0.95, { x: p.x, z: p.z }); fx.ring(p.x, 0.1, p.z, "#ffe08a", 3.2, 0.5); fx.staub(p.x, 0, p.z, 12, 1.1); fx.funken(p.x, 0.6, p.z, 16, [FEUER, WASSER, "#fff"]); fx.wackeln(0.25); fx.ring(q.x, 0.1, q.z, i ? FEUER : WASSER, 2.2, 0.95); break;
        case "land": B.anim(i, "land", 0.6); fx.ring(p.x, 0.1, p.z, c, 3.6, 0.55); fx.ring(p.x, 0.12, p.z, "#fff", 2.2, 0.4); fx.staub(p.x, 0, p.z, 18, 1.4); fx.funken(p.x, 0.3, p.z, 18, i ? ["#8fe9ff", "#fff"] : ["#ffcf6a", "#ff7a2c"]); fx.wackeln(0.55); if (!o.an) B.anim(1 - i, "jubel", 1); break;
        case "five": B.anim(i, "five", 0.75, o); B.anim(1 - i, "five", 0.75, h); setTimeout(function () { var x = (h.x + o.x) / 2, z = (h.z + o.z) / 2; fx.funken(x, 2.3, z, 34, [FEUER, WASSER, "#fff6c8"], 1.1); fx.ring(x, 2.2, z, "#fff0b0", 2.4, 0.45); fx.blitz(x, 2.2, z, "#fff0c0", 2.6); fx.wackeln(0.2); }, 210); break;
        case "kessel": B.anim(i, "kanal", 1, p); if (i) fx.strom(hand, { x: p.x, y: 1, z: p.z }, 26, 1); else fx.strom(hand, { x: p.x, y: 0.4, z: p.z }, 26, 0); break;
        case "dampf": B.anim(0, "kanal", 1.5, p); B.anim(1, "kanal", 1.5, p); [0, 220, 440, 660].forEach(function (z, n) { setTimeout(function () { if (!welt) return; fx.spirale(p.x, 0.6, p.z, 46, 4.6, 1.5, FEUER, WASSER); fx.dampf(p.x, 1, p.z, 12, 1.1 + n * 0.15); }, z); }); fx.band({ x: held[0].x, y: 1.1, z: held[0].z }, { x: held[1].x, y: 1.1, z: held[1].z }, FEUER, WASSER, 1.4); setTimeout(function () { fx.ring(p.x, 1, p.z, "#fff", 7, 0.9); fx.blitz(p.x, 2, p.z, "#fff", 3); fx.wackeln(0.7); }, 700); break;
        case "gong": B.anim(i, "schlag", 0.6, p); if (v) v.z = 1; setTimeout(function () { fx.ring(p.x, 1.2, p.z, "#ffd36b", 4.6, 0.8); fx.ring(p.x, 1.2, p.z, c, 3, 0.6); fx.wackeln(0.2); }, 180); break;
        case "gongs": var a = objs[e.o[0]].g.position, b = objs[e.o[1]].g.position; setTimeout(function () { fx.band({ x: a.x, y: 1.4, z: a.z }, { x: b.x, y: 1.4, z: b.z }, FEUER, WASSER, 1.6); [a, b].forEach(function (g) { fx.ring(g.x, 1, g.z, "#fff3c0", 9, 1.1); fx.funken(g.x, 1.4, g.z, 26, [FEUER, WASSER, "#ffe08a"]); }); fx.wackeln(0.7); }, 260); break;
        case "seal": var s = e.o.map(function (n) { return objs[n].g.position; }); s.forEach(function (g) { fx.ring(g.x, 0.2, g.z, farbe(e.ch), 4, 0.8); fx.spirale(g.x, 0.1, g.z, 26, 3, 0.8, farbe(e.ch), "#fff"); }); if (s[1]) fx.band({ x: s[0].x, y: 1.2, z: s[0].z }, { x: s[1].x, y: 1.2, z: s[1].z }, FEUER, WASSER, 1.7); B.anim(0, "staunen", 0.9); B.anim(1, "staunen", 0.9); fx.wackeln(0.4); break;
        case "vines": B.anim(0, "zauber", 0.7, p); fx.strom(hand, { x: p.x, y: 0.8, z: p.z }, 34, 0); setTimeout(function () { fx.feuer(p.x, 0.3, p.z, 40, 1.3); fx.blitz(p.x, 1.5, p.z, FEUER, 2.4); }, 190); break;
        case "ice": B.anim(0, "zauber", 0.7, p); fx.strom(hand, { x: p.x, y: 0.8, z: p.z }, 34, 0); setTimeout(function () { fx.dampf(p.x, 0.5, p.z, 12); fx.wasser(p.x, 0.9, p.z, 30); }, 190); break;
        case "crust": B.anim(1, "zauber", 0.7, p); fx.strom(hand, { x: p.x, y: 0.8, z: p.z }, 40, 1); setTimeout(function () { fx.dampf(p.x, 0.6, p.z, 22, 1.2); fx.funken(p.x, 0.5, p.z, 12, "#ff7a2c"); }, 190); break;
        case "seed": B.anim(1, "zauber", 0.7, p); fx.strom(hand, { x: p.x, y: 0.7, z: p.z }, 40, 1); fx.ring(p.x, 0.5, p.z, "#a6f0a0", 3, 0.8); break;
        case "altar": B.anim(i, "zauber", 0.8, p); fx.strom(hand, { x: p.x, y: 1.6, z: p.z }, 40, i); setTimeout(function () { if (i) fx.wasser(p.x, 1.5, p.z, 40, 1.4); else fx.feuer(p.x, 1.4, p.z, 46, 1.4); fx.ring(p.x, 0.1, p.z, c, 6, 0.9); fx.blitz(p.x, 2, p.z, c, 3); fx.wackeln(0.6); L.eyes.forEach(function (y) { var g = P(y.x, y.y); fx.funken(g.x, 1.8, g.z, 30, ["#ff5040", "#ffb090"]); fx.ring(g.x, 0.2, g.z, "#ff5040", 5, 0.8); }); }, 230); break;
        case "lever": case "timer": case "duo": B.anim(i, "zug", 0.5, p); fx.funken(p.x, 1.5, p.z, 12, farbe(L.objs[e.o].ch)); break;
        case "duos": var da2 = objs[e.o[0]].g.position, db2 = objs[e.o[1]].g.position; setTimeout(function () { fx.band({ x: da2.x, y: 1.4, z: da2.z }, { x: db2.x, y: 1.4, z: db2.z }, FEUER, WASSER, 1.6); [da2, db2].forEach(function (g) { fx.ring(g.x, 1, g.z, "#fff3c0", 9, 1.1); fx.funken(g.x, 1.4, g.z, 26, [FEUER, WASSER, "#ffe08a"]); }); fx.wackeln(0.7); }, 260); break;
        case "mirror": B.anim(i, "zug", 0.5, p); fx.funken(p.x, 1.2, p.z, 10, "#dff6ff", 0.7); break;
        case "push": fx.staub(p.x, 0, p.z, 8, 0.8); fx.wackeln(0.06); break;
        case "sink": if (stBloecke[e.b]) stBloecke[e.b].ziel = [e.x, e.y]; fx.wackeln(0.4); setTimeout(function () { var w = L.base[e.y * L.w + e.x]; if (w === "L") { fx.feuer(p.x, 0, p.z, 30, 1.4); fx.dampf(p.x, 0.2, p.z, 14); } else if (w === "W") fx.wasser(p.x, 0, p.z, 46, 1.4); else fx.staub(p.x, 0, p.z, 16, 1.2); }, 260); break;
        case "open": case "close": k = objs[e.o]; if (k && k.o.t === "door") { fx.staub(k.g.position.x, 0, k.g.position.z, 12, 1); if (e.k === "open") { fx.funken(k.g.position.x, 1.2, k.g.position.z, 10, farbe((k.o.need || k.o.any)[0]), 0.7); fx.ring(k.g.position.x, 0.3, k.g.position.z, farbe((k.o.need || k.o.any)[0]), 4.5, 0.8); fx.blitz(k.g.position.x, 1.6, k.g.position.z, farbe((k.o.need || k.o.any)[0]), 1.6); } fx.wackeln(e.k === "open" ? 0.3 : 0.12); } break;
        case "lit": L.objs.forEach(function (o) { if (o.t === "crystal" && o.ch === e.ch) { var g = P(o.x, o.y); fx.ring(g.x, 0.8, g.z, farbe(e.ch), 5, 0.8); fx.funken(g.x, 1, g.z, 26, [farbe(e.ch), "#fff"]); } }); break;
        case "hit": var g2 = P(e.x, e.y); fx.funken(g2.x, 1, g2.z, 26, e.why === "eye" ? ["#ff5a48", "#ffd0b0"] : ["#9fd8ff", "#c9a2ff"]); fx.staub(g2.x, 0.6, g2.z, 14, 1.1); B.anim(i, "weg", 0.6); var g3 = P(e.x1, e.y1); setTimeout(function () { fx.ring(g3.x, 0.1, g3.z, c, 2.4, 0.5); fx.spirale(g3.x, 0, g3.z, 20, 2, 0.7, c, "#fff"); }, 280); fx.wackeln(0.5); break;
        case "zurueck": B.anim(i, "weg", 0.5); break;
        case "shard": fx.funken(p.x, 0.9, p.z, 30, ["#ffe08a", "#fff6d8", "#ffb84a"]); fx.ring(p.x, 0.6, p.z, "#ffe08a", 2.6, 0.5); fx.blitz(p.x, 1.4, p.z, "#ffd070", 1.8); break;
        case "win": B.sieg(); break;
      }
    };
    B.sieg = function () {
      K.mode = "sieg"; K.t = 0; K.mitte = null; B.anim(0, "tanz", 60); B.anim(1, "tanz", 60);
      var m = { x: (held[0].x + held[1].x) / 2, z: (held[0].z + held[1].z) / 2 }, w = welt;
      [0, 1, 2, 3, 4, 5].forEach(function (n) { setTimeout(function () { if (welt !== w || K.mode !== "sieg") return; held.forEach(function (h, i) { fx.spirale(h.x, h.y, h.z, 30, 5, 1, i ? WASSER : FEUER, "#fff6d0"); fx.ring(h.x, 0.1, h.z, i ? WASSER : FEUER, 4, 0.8); }); fx.schnipsel(m.x, 1.2, m.z, 26); if (n % 2 === 0) fx.band({ x: held[0].x, y: held[0].y + 1.2, z: held[0].z }, { x: held[1].x, y: held[1].y + 1.2, z: held[1].z }, FEUER, WASSER, 0.9); }, n * 420); });
      fx.blitz(m.x, 3, m.z, "#fff0c0", 3); fx.wackeln(0.5);
    };

    /* ---------- Einzelbild ---------- */
    var emit = 0, bilder = 0, fenster = 0, marke = new T.Mesh(new T.RingGeometry(0.72, 0.86, 36), glow("#fff", 0.9)); marke.rotation.x = -Math.PI / 2; marke.renderOrder = 4; scene.add(marke); marke.visible = false;
    B.marke = function (a, i) { marke.visible = !!a; if (a) { marke.position.set(a.x * U, 0.14, a.y * U); marke.material.color.set(a.no ? "#ff7a6a" : a.t === "wurf" || a.t === "five" ? "#ffe08a" : i ? WASSER : FEUER); marke.scale.setScalar(1 + Math.sin(zeit * 6) * 0.07); } };
    function vis(v, dt) {
      var o = v.o, t = o.t, g = v.g, f = 1 - Math.exp(-dt * 9), an, z;
      if (t === "plate" || t === "seal") { an = t === "seal" && st.on[o.ch] || root.TempelKern.blockAt(st, o.x, o.y) >= 0 && o.who === undefined || st.h.some(function (h, i) { return !h.fly && Math.round(h.x) === o.x && Math.round(h.y) === o.y && (o.who === undefined || o.who === i); }); v.a += ((an ? 1 : 0) - v.a) * f; v.top.position.y = 0.09 - v.a * 0.08; v.top.material.emissiveIntensity = 0.12 + v.a * 0.75; v.licht.material.opacity = v.a * 0.55; v.sym.material.opacity = 0.65 + v.a * 0.35; }
      else if (t === "door") { v.a += ((st.open[o.k] ? 1 : 0) - v.a) * (1 - Math.exp(-dt * 6)); v.blatt.position.y = -v.a * 2.02; v.blatt.position.x = v.a > 0.03 && v.a < 0.96 ? Math.sin(zeit * 60) * 0.02 : 0; v.blatt.visible = v.a < 0.985; }
      else if (t === "bridge") { v.a = Math.max(0, Math.min(1.6, v.a + (st.open[o.k] ? dt : -dt) * 2.6)); v.planken.forEach(function (m, n) { var p = sm(v.a - n * 0.15 - ((o.x + o.y) % 3) * 0.08); m.position.y = -0.09 - (1 - p) * 4; m.visible = p > 0.01; m.rotation.z = (1 - p) * 1.4; }); if (st.filled[o.y * L.w + o.x]) v.planken.forEach(function (m) { m.visible = true; m.position.y = -0.09; }); }
      else if (t === "lever") { v.a += ((st.on[o.ch] ? 1 : 0) - v.a) * f; v.hebel.rotation.z = 0.7 - v.a * 1.4; }
      else if (t === "duo") { var ziel = st.on[o.ch] ? 1 : st.duo[o.k] > 0 ? 0.55 : 0; v.a += (ziel - v.a) * f; v.hebel.rotation.z = 0.7 - v.a * 1.4; v.hebel2.rotation.z = -(0.7 - v.a * 1.4); if (v.ring2) v.ring2.material.emissiveIntensity = 0.55 + v.a * 1.3 + (st.duo[o.k] > 0 && !st.on[o.ch] ? Math.sin(zeit * 10) * 0.35 : 0); }
      else if (t === "timer") { z = Math.max(0, st.timer[o.ch] || 0) / o.s; v.uhr.rotation.y += dt * (z > 0 ? 9 : 1.2); v.uhr.scale.setScalar(1 + (z > 0 ? Math.sin(zeit * (22 - z * 12)) * 0.14 : 0)); v.bogen.visible = z > 0; if (z > 0) v.bogen.geometry.setDrawRange(0, Math.ceil(z * 40) * 6); }
      else if (t === "gong") { v.z = Math.max(0, v.z - dt * 0.5); v.gong.rotation.x = Math.sin(zeit * 13) * v.z * 0.5; v.top.material.emissiveIntensity = st.on[o.ch] ? 0.6 : 0.1 + v.z * 0.8; }
      else if (t === "kessel") { z = st.heat[o.k] || [0, 0]; an = st.on[o.ch]; v.top.material.emissiveIntensity = an ? 0.5 : z[0] > 0 ? 0.5 + Math.sin(zeit * 9) * 0.15 : 0; v.nass.visible = an || z[1] > 0; if (Math.random() < dt * 22) { if (an || z[0] > 0) fx.feuer(g.position.x, 0, g.position.z, 1, 0.8); if (an) fx.dampf(g.position.x, 1, g.position.z, 1, 0.8); } }
      else if (t === "altar") { an = st.on[o.ch]; v.a += ((an ? 1 : 0) - v.a) * f; v.kern.rotation.y += dt * (1 + v.a * 4); v.kern.position.y = 1.6 + Math.sin(zeit * 2 + o.x) * 0.08; v.kern.material.emissiveIntensity = 0.35 + v.a; v.licht.material.opacity = 0.12 + v.a * 0.65; if (an && Math.random() < dt * 26) { if (o.who) fx.wasser(g.position.x, 1.4, g.position.z, 1, 0.6); else fx.feuer(g.position.x, 1.3, g.position.z, 1, 0.9); } }
      else if (t === "crystal") { an = st.hit[o.k]; v.a += ((an ? 1 : 0) - v.a) * f; v.k.rotation.y += dt * (0.2 + v.a * 1.6); v.k.children.forEach(function (m) { m.material.emissiveIntensity = 0.08 + v.a * (0.9 + Math.sin(zeit * 5) * 0.15); }); v.licht.material.opacity = v.a * 0.7; v.sym.material.opacity = 0.35 + 0.6 * v.a; }
      else if (t === "mirror") { z = st.mir[o.k] ? -Math.PI / 4 : Math.PI / 4; v.a += (z - v.a) * (1 - Math.exp(-dt * 8)); v.sp.rotation.y = v.a; }
      else if (t === "vines" || t === "ice" || t === "crust") { if (st.dead[o.k]) { v.a = Math.min(1, v.a + dt * (t === "ice" ? 1.6 : 2)); if (t === "ice") g.scale.set(1 + v.a * 0.15, Math.max(0.01, 1 - v.a), 1 + v.a * 0.15); else g.scale.setScalar(Math.max(0.01, 1 - v.a)); if (v.a < 0.9 && t === "vines") fx.feuer(g.position.x, 0.4, g.position.z, 1, 1); g.visible = v.a < 1; } else { v.a = 0; g.visible = true; g.scale.setScalar(1); if (v.teile) g.rotation.y = Math.sin(zeit * 1.3 + o.x) * 0.06; if (v.licht) { v.licht.material.opacity = 0.42 + Math.sin(zeit * 3 + o.x) * 0.14; if (Math.random() < dt * 5) fx.feuer(g.position.x, 0.8, g.position.z, 1, 0.5); } } }
      else if (t === "shade") { an = root.TempelKern.lured(L, st) === o; v.ring.material.opacity = an ? 1 : 0.5 + Math.sin(zeit * 2.4) * 0.2; if (Math.random() < dt * (an ? 30 : 6)) { z = Math.random() * 6.28; fx.t(g.position.x + Math.cos(z) * 0.7, 0.05, g.position.z + Math.sin(z) * 0.7, 0, fx.r(0.6, 1.8), 0, 0.9, 0.35, "#a56bff", 0, 0, true); } }
      else if (t === "pad") { v.pf.forEach(function (m, n) { m.material.opacity = 0.25 + 0.75 * Math.max(0, Math.sin(zeit * 6 - n * 1.1)); }); an = st.h.some(function (h) { return !h.fly && Math.round(h.x) === o.x && Math.round(h.y) === o.y; }); v.ziel.material.opacity = an ? 0.9 : 0.25; v.ziel.scale.setScalar(1 + (an ? Math.sin(zeit * 6) * 0.15 : 0)); }
      else if (t === "seed") { an = st.dead[o.k]; v.a = an ? Math.min(3, v.a + dt * 1.8) : 0; v.keim.scale.setScalar(1 + Math.min(1, v.a) * 1.2 + Math.sin(zeit * 2) * 0.05); v.blatt.forEach(function (b, n) { var p = Math.max(0, Math.min(1, v.a - n * 0.32)), e = p >= 1 ? 1 : p <= 0 ? 0.001 : 1 + 2.4 * Math.pow(p - 1, 3) + 1.4 * Math.pow(p - 1, 2); if (p > 0 && p < 0.2 && Math.random() < 0.5) fx.funken(b.position.x, 0, b.position.z, 3, "#b8f0a0", 0.5); b.scale.setScalar(Math.max(0.001, e)); b.visible = an; }); }
      else if (t === "exit") { an = st.h[o.who] && Math.round(st.h[o.who].x) === o.x && Math.round(st.h[o.who].y) === o.y; v.a += ((an ? 1 : 0) - v.a) * f; v.saeule.material.opacity = 0.07 + v.a * 0.25; v.saeule.rotation.y += dt; if (Math.random() < dt * (an ? 34 : 7)) { z = Math.random() * 6.28; fx.t(g.position.x + Math.cos(z) * 0.65, 0.1, g.position.z + Math.sin(z) * 0.65, -Math.sin(z), fx.r(1, 2.4), Math.cos(z), 1, 0.3, o.who ? WASSER : FEUER, 0, 0, true); } }
      else if (t === "shard") { an = st.got.indexOf(o.n) >= 0; v.a = an ? Math.min(1, v.a + dt * 2.6) : 0; g.visible = v.a < 1; v.k.rotation.y += dt * (2 + v.a * 22); v.k.position.y = 0.8 + Math.sin(zeit * 2.2 + o.x) * 0.1 + v.a * 1.9; v.k.scale.set(1 - v.a, 1.5 * (1 - v.a), 1 - v.a); }
      else if (t === "eye") {
        var s = st.eyes[v.n], off = root.TempelKern.eyeOff(L, st, o), lock = !off && s.cold === 1; v.a += ((off ? 1 : 0) - v.a) * (1 - Math.exp(-dt * 2.2)); if (lock && !v.sah && B.beiTon) B.beiTon("blick", o); v.sah = lock; if (off && !v.aus) { v.aus = 1; if (B.beiTon) B.beiTon("besiegt", o); var gp = g.position; [0, 260, 520, 780].forEach(function (q) { setTimeout(function () { fx.funken(gp.x, 1.8, gp.z, 26, ["#ffe0a0", "#ff8a5a", "#fff"]); fx.ring(gp.x, 0.2, gp.z, "#ffd9a0", 6, 0.8); fx.staub(gp.x, 0.3, gp.z, 14, 1.5); fx.wackeln(0.7); }, q); }); } if (!off) v.aus = 0;
        var wut = (o.fury || []).filter(function (c) { return st.on[c]; }).length, ry = Math.PI / 2 - s.a, d = ry - v.boss.rotation.y; while (d > Math.PI) d -= 6.283; while (d < -Math.PI) d += 6.283; if (!off) v.boss.rotation.y += d * f; v.boss.position.y = 0.45 + Math.sin(zeit * 1.8 + v.n) * 0.13 * (1 - v.a) - v.a * 0.4 + (wut && !off ? Math.abs(Math.sin(zeit * 9)) * 0.05 * wut : 0); v.boss.rotation.z = v.a * 0.35 * Math.cos(v.a * 9); v.boss.rotation.x = v.a * 0.25;
        if (v.riese) { root.TempleHeroes.animate(v.riese, zeit * 0.8, dt, false, ruhig); var ar = v.riese.userData.templeHero.arms, heb = off ? 0 : lock ? 0.35 : 0.75 + wut * 0.12 + Math.sin(zeit * 2.2) * 0.12; ar[0].rotation.x = ar[1].rotation.x = -heb; ar[0].rotation.z = -0.3; ar[1].rotation.z = 0.3; }
        if (v.fluegel) v.fluegel.forEach(function (w, i) { w.rotation.y = (i ? 1 : -1) * (0.25 + (1 - v.a) * Math.sin(zeit * (2.4 + wut)) * 0.28); w.rotation.z = (i ? -1 : 1) * v.a * 0.7; });
        if (v.ringe) { v.ringe[0].rotation.z += dt * (1 - v.a) * 1.3; v.ringe[1].rotation.z -= dt * (1 - v.a) * 0.9; v.ringe[1].rotation.y += dt * (1 - v.a) * 0.6; v.iris.material.color.copy(v.f); }
        v.f.set(off ? "#5a6a7a" : lock ? "#7a35ff" : wut > 1 ? "#ff1408" : "#ff3524"); v.auge.material.color.lerp(v.f, f); v.auge.material.opacity = off ? 0.15 : 0.75 + Math.sin(zeit * 7) * 0.15; v.auge.position.set(Math.cos(s.a) * 0.6, 1.75 - v.a * 0.9, Math.sin(s.a) * 0.6); v.blick.visible = !off; v.kreis.visible = !off; v.blick.material.uniforms.c1.value.copy(v.f);
        if (!off) { var l = 0.6, cs = Math.cos(s.a), sn = Math.sin(s.a); while (l < o.r) { l += 0.14; if (!root.TempelKern.sight(L, st, o.x, o.y, o.x + cs * l, o.y + sn * l) || root.TempelKern.blockAt(st, Math.round(o.x + cs * l), Math.round(o.y + sn * l)) >= 0) break; var bb = L.base[Math.round(o.y + sn * l) * L.w + Math.round(o.x + cs * l)]; if (bb === "#" || bb === "O" || bb === undefined) break; } v.blick.scale.x = l * U; v.blick.material.uniforms.c2.value.r = l; v.blick.rotation.y = -s.a; }
      }
    }
    B.bild = function (dt, voll) {
      zeit += dt; uni.t.value = zeit; if (!welt) return;
      if (auf < 1) { B.auftritt = (B.auftritt || 0) + dt * 2; hebe(B.auftritt); var fertig = B.auftritt > 2.1; B.deko.visible = B.auftritt > 1; objs.forEach(function (v) { if (v) v.g.visible = B.auftritt > 0.9 + 0.02 * v.o.x; }); if (fertig) { auf = 1; B.auftritt = 0; } } else B.auftritt = 0;
      held.forEach(function (h, i) {
        var s = st.h[i], f = s.fly ? 1 : 1 - Math.exp(-dt * 55), ox = h.x, oz = h.z, gx = s.x * U, gz = s.y * U; if (Math.hypot(gx - h.x, gz - h.z) > 2.4 && !s.fly) f = 1; h.x += (gx - h.x) * f; h.z += (gz - h.z) * f; var v = Math.hypot(h.x - ox, h.z - oz) / Math.max(dt, 0.001); if (v > 14) v = 0; h.sp += (v - h.sp) * Math.min(1, dt * 26);
        if (h.sp > 0.7 && !h.an && !s.fly) { var z = Math.atan2(h.x - ox, h.z - oz), d = z - h.ry; while (d > Math.PI) d -= 6.283; while (d < -Math.PI) d += 6.283; h.ry += d * Math.min(1, dt * 24); }
        if (K.mode === "sieg") { /* Himmelsspirale: beide steigen auf und tanzen umeinander */
          if (!K.mitte) { K.mitte = { x: (held[0].x + held[1].x) / 2, z: (held[0].z + held[1].z) / 2 }; K.r0 = Math.hypot(held[0].x - held[1].x, held[0].z - held[1].z) / 2; K.w0 = Math.atan2(held[0].z - held[1].z, held[0].x - held[1].x); }
          var u = sm((K.t - 0.35) / 1.3), wi = K.w0 + i * Math.PI + (ruhig ? 0 : u * u * K.t * 2.1), ra = K.r0 + (1.25 - K.r0) * u; h.x = K.mitte.x + Math.cos(wi) * ra; h.z = K.mitte.z + Math.sin(wi) * ra; h.hoch = u * (2.5 + Math.sin(zeit * 1.7) * 0.25); h.sp = 0;
          if (u > 0.05 && !ruhig) for (var q = 0; q < 2; q++) fx.t(h.x, h.hoch + fx.r(0.2, 1.2), h.z, 0, -0.6, 0, 1.1, fx.r(0.4, 0.8), q ? "#fff6d0" : i ? WASSER : FEUER, i && q ? 2 : 0, 0, true, 0.05);
        } else h.hoch = 0;
        h.g.userData.flug = !!s.fly; pose(i, dt); h.y += h.hoch; h.g.position.set(h.x, h.y, h.z); h.g.rotation.y = h.ry; h.g.visible = auf >= 1 || B.auftritt > 1.4; h.l.position.set(h.x, h.y + 1.7, h.z + 0.4); h.l.intensity = 0.5 + Math.sin(zeit * (i ? 3 : 11)) * 0.06; h.ring.position.set(h.x, 0.07, h.z); h.ring.visible = K.mode === "spiel" && h.g.visible; h.ring.material.opacity = i === B.aktiv ? 0.55 + Math.sin(zeit * 4) * 0.2 : 0.3; h.ring.scale.setScalar(i === B.aktiv ? 1 : 0.82);
      });
      /* Nähe verbindet: Funken kreisen zwischen den beiden */
      var a = held[0], b = held[1], nah = Math.hypot(a.x - b.x, a.z - b.z); if (nah < 2.9 && Math.random() < dt * 14 && !ruhig) { var w = zeit * 5; for (var s2 = 0; s2 < 2; s2++) fx.t((a.x + b.x) / 2 + Math.cos(w + s2 * 3.14) * 1.35, 0.5 + Math.sin(w * 1.3 + s2 * 2) * 0.4 + 0.4, (a.z + b.z) / 2 + Math.sin(w + s2 * 3.14) * 1.35, 0, 0.25, 0, 0.8, 0.32, s2 ? WASSER : FEUER, 0, 0, true); }
      objs.forEach(function (v) { if (v) vis(v, dt); });
      stBloecke.forEach(function (q, i) { var p = st.blocks[i], y = 0; if (p) { q.g.visible = true; q.weg = 0; q.g.rotation.set(0, 0, 0); if (Math.hypot(p[0] * U - q.x, p[1] * U - q.z) > U * 1.6) { q.x = p[0] * U; q.z = p[1] * U; } q.lx = p[0]; q.lz = p[1]; } else { q.weg = (q.weg || 0) + dt; if (q.weg < 0.02 + dt && q.ziel) { q.lx = q.ziel[0]; q.lz = q.ziel[1]; } y = -Math.min(1.25, Math.max(0, q.weg - 0.22) * 5); } if (q.lx === undefined) return; var f = 1 - Math.exp(-dt * 13); q.x += (q.lx * U - q.x) * f; q.z += (q.lz * U - q.z) * f; q.g.position.set(q.x, y, q.z); });
      stGeister.forEach(function (q) {
        if (q.schweb) { q.schweb.position.y = q.y + Math.sin(zeit * 0.5 + q.f) * 0.5; return; }
        var aus = root.TempelKern.patrolOff(L, st, q.p), c = root.TempelKern.patrolPos(q.p, st.t), ox = q.g.position.x, oz = q.g.position.z; q.a += ((aus ? 0 : 1) - q.a) * (1 - Math.exp(-dt * 3)); if (aus && q.a > 0.1 && Math.random() < 0.5) fx.t(ox + fx.r(-0.5, 0.5), 1, oz + fx.r(-0.5, 0.5), 0, 1.5, 0, 0.8, 0.5, "#d8f0ff", 2, 0, true); q.g.visible = q.a > 0.02; q.g.scale.setScalar(Math.max(0.01, q.a)); q.g.position.set(c[0] * U, 0.25 + Math.sin(zeit * 2.6 + c[0]) * 0.15, c[1] * U); if (Math.hypot(q.g.position.x - ox, q.g.position.z - oz) > 0.001) { var z = Math.atan2(q.g.position.x - ox, q.g.position.z - oz), d = z - q.g.rotation.y; while (d > Math.PI) d -= 6.283; while (d < -Math.PI) d += 6.283; q.g.rotation.y += d * Math.min(1, dt * 7); } if (q.mix) q.mix.update(dt); if (Math.random() < dt * 9 * q.a) fx.t(q.g.position.x + fx.r(-0.4, 0.4), 0.4, q.g.position.z + fx.r(-0.4, 0.4), 0, 0.2, 0, 1, 0.55, "#7fb8ff", 0, 0, true);
      });
      /* Lichtstrahlen */
      (st.segs || []).forEach(function (s, i) { var m = stStrahl[i]; if (!m) { var pg = new T.PlaneGeometry(1, 0.62); m = new T.Group(); var p1 = new T.Mesh(pg, mStrahl), p2 = new T.Mesh(pg, mStrahl); p1.rotation.x = -Math.PI / 2; m.add(p1, p2); p1.renderOrder = p2.renderOrder = 4; welt.add(m); stStrahl[i] = m; } var dx = (s[2] - s[0]) * U, dz = (s[3] - s[1]) * U, l = Math.hypot(dx, dz); m.visible = l > 0.1 && auf >= 1; m.position.set((s[0] + s[2]) / 2 * U, 0.95, (s[1] + s[3]) / 2 * U); m.rotation.y = -Math.atan2(dz, dx); m.scale.x = l; if (Math.random() < dt * 8) { var u = Math.random(); fx.t(s[0] * U + dx * u, 0.95 + fx.r(-0.2, 0.2), s[1] * U + dz * u, 0, 0.2, 0, 1, 0.22, "#fff3c0", 2, 0, true); } });
      for (var i = (st.segs || []).length; i < stStrahl.length; i++) stStrahl[i].visible = false;
      /* Umgebung */
      emit += dt; if (emit > (klein ? 0.09 : 0.05)) { emit = 0; fackeln.forEach(function (q) { if (Math.random() < 0.55 && B.deko.visible) fx.t(q.p.x + fx.r(-0.1, 0.1), q.p.y, q.p.z + fx.r(-0.1, 0.1), fx.r(-0.15, 0.15), fx.r(0.8, 1.6), 0, 0.55, 0.55, look.glut, 0, 0, true, 0.06); q.l.material.opacity = 0.45 + Math.random() * 0.16; }); fx.t(K.x + fx.r(-15, 15), fx.r(0.2, 4), K.z + fx.r(-11, 11), fx.r(-0.3, 0.3), fx.r(0.05, 0.35), fx.r(-0.3, 0.3), 3.5, 0.17, look.staub, 0, 0, true, 0.1); if (st.blocks.length || 1) L.base.forEach(function (c, n) { if (c === "L" && !st.filled[n] && Math.random() < 0.02) fx.feuer(n % L.w * U, -0.2, (n / L.w | 0) * U, 1, 0.7); if (c === "W" && !st.filled[n] && Math.random() < 0.012) fx.t(n % L.w * U + fx.r(-0.6, 0.6), -0.2, (n / L.w | 0) * U + fx.r(-0.6, 0.6), 0, 0.4, 0, 1, 0.3, "#c8f6ff", 2, 0, true); }); }
      fx.tick(dt); kamera(dt); if (voll !== false) ren.render(scene, cam);
      /* Bildrate halten: erst Auflösung, dann Schatten */
      bilder++; fenster += dt; if (fenster > 1.6) { var fps = bilder / fenster; bilder = fenster = 0; if (!opt.voll && document.visibilityState === "visible") { if (fps < 42 && PR > 0.62) { PR = Math.max(0.6, PR * 0.86); B.groesse(W, H); } else if (fps < 34 && ren.shadowMap.enabled && PR <= 0.85) { ren.shadowMap.enabled = false; scene.traverse(function (o) { if (o.material && o.material.isMaterial) o.material.needsUpdate = true; }); } else if (fps > 57 && PR < maxPR * 0.98 && !soft) { PR = Math.min(maxPR, PR * 1.06); B.groesse(W, H); } } }
    };
    B.info = function () { return { rufe: ren.info.render.calls, dreiecke: ren.info.render.triangles, pr: PR, schatten: ren.shadowMap.enabled, teilchen: fx.anzahl(), soft: soft }; };
    B.farbe = farbe; B.renderer = ren; B.scene = scene;
    return B;
  };
})(window);
