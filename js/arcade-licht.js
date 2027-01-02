// Ein Partikelfeld pro Welt. Alle Bewegungen laufen auf der GPU.
// Motiv, Farben, Radius, Grösse, Auftrieb, Wind, Leuchtkraft.
(() => {
  const motive = {
    blatt: "M6 51Q3 4 57 10Q55 58 13 51L46 20Z",
    bluete: "M31 56C-5 31 12 -2 30 14C52 -6 68 27 31 56Z",
    note: "M20 46V13L53 6V39C53 53 30 55 35 42Q38 35 47 36V18L26 23V48C24 61 2 62 7 51Q10 44 20 46",
    funke: "M31 2L40 40L30 61L24 37Z",
    stern: "M32 2L37 26L62 32L37 37L32 62L26 37L2 32L26 26Z",
    band: "M12 13L53 25L49 47L6 36Z",
    rune: "M32 3L57 32L32 61L7 32ZM32 16L20 32L32 48L44 32Z",
    wabe: "M32 4L56 18V46L32 60L8 46V18ZM32 13L16 22V42L32 51L48 42V22Z",
    staub: "M42 32a10 10 0 1 1-20 0a10 10 0 1 1 20 0",
  };
  const welten = {
    menschheit: ["staub", 0xffac4e, 0xffeca4, 32, 0.13, 0.31, 0.48, 0.39],
    "neon-realm": ["rune", 0xb572ff, 0x74f7ef, 48, 0.57, 0.69, 0.3, 0.73],
    "neon-racer": ["funke", 0x58e2ff, 0xff568d, 39, 0.47, 1.7, -0.92, 0.72],
    lebenspfad: ["bluete", 0xff7773, 0xffe5b2, 40, 0.54, -0.87, 0.66, 0.86],
    "neon-park": ["band", 0xff367e, 0x33e7ff, 26, 0.25, -1.8, 1.45, 0.93],
    "neon-wildnis": ["blatt", 0xe5c045, 0x80cc46, 23, 0.32, -0.69, 0.53, 0.87],
    traumhaus: ["staub", 0xffdea1, 0xfff8db, 12, 0.096, 0.08, 0.11, 0.36],
    "neon-survivor": ["funke", 0xfa3527, 0xffc86e, 86, 0.83, 3.9, 0.54, 0.84],
    "neon-zusammen": ["rune", 0xff772c, 0x54efff, 23, 0.3, 0.74, 0.16, 0.66],
    "neon-dungeon": ["funke", 0xff6028, 0xffb65a, 18, 0.18, 1.22, 0.1, 0.94],
    "neon-jump": ["stern", 0xb778ff, 0x8de5ff, 38, 0.35, -0.37, -1.2, 0.72],
    "neon-jump-kampagne": [
      "note",
      0xff88dc,
      0x85edff,
      35,
      0.45,
      0.81,
      0.24,
      0.78,
    ],
    "tempel-kampagne": [
      "blatt",
      0xffca60,
      0x64f7bc,
      27,
      0.31,
      0.39,
      0.27,
      0.73,
    ],
    "nexus-wacht": ["wabe", 0x62e6ff, 0xc192ff, 56, 0.84, 1.21, 0, 0.53],
    "prisma-rallye": ["band", 0xffce35, 0xf580f1, 31, 0.4, -2.12, 1.46, 0.87],
  };
  // Farbtemperaturen, Motiv und Sichtweite der beleuchteten Luft pro Schauplatz.
  const lichtplan = {
    "neon-realm": ["polar", "#9357f3", "#63ede5", 17, 0.46, 1],
    lebenspfad: ["morgen", "#ffbf63", "#ffe7b6", 11, 0.52, -1],
    traumhaus: ["fenster", "#ffb381", "#ffe9b4", 5, 0.46, 1],
    menschheit: ["rauch", "#ff9856", "#ffda96", 7, 0.46, -1],
    "neon-park": ["show", "#ff5185", "#70eaff", 15, 0.66, 1],
    "neon-wildnis": ["wald", "#98db91", "#ffec95", 10, 0.59, -1],
    "neon-dungeon": ["krypta", "#ff8a37", "#9484ff", 8, 0.69, 1],
    "neon-survivor": ["reaktor", "#ff6627", "#32f4f0", 14, 0.56, -1],
    "neon-racer": ["tunnel", "#ff5e98", "#45eeff", 18, 0.67, 1],
    "neon-jump": ["polar", "#ee65e5", "#5aeaff", 9, 0.73, -1],
    "neon-zusammen": ["elemente", "#ff8f45", "#38cfff", 6, 0.57, -1],
    "neon-jump-kampagne": ["konzert", "#ff7eab", "#ffed87", 10, 0.49, 1],
    "tempel-kampagne": ["ruine", "#ffc477", "#57dfb0", 6, 0.62, -1],
    "nexus-wacht": ["schild", "#54eaff", "#a27cff", 9, 0.58, 1],
    "prisma-rallye": ["prisma", "#fc88d2", "#ffdf78", 10, 0.59, -1],
  };
  // Licht einmal in eine Textur backen. Tiefentest hält nahe Figuren und Hindernisse frei.
  function luft(T, scene, name) {
    const [typ, warm, kalt, tiefe, kraft, seite] = lichtplan[name];
    const canvas = document.createElement("canvas");
    canvas.width = 512;
    canvas.height = 256;
    const c = canvas.getContext("2d");
    let seed = typ.charCodeAt(0) * 31 + typ.length;
    const rnd = () =>
      (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
    c.globalCompositeOperation = "lighter";
    function schein(x, y, w, h, col, alpha) {
      c.save();
      c.translate(x, y);
      c.scale(w, h);
      c.globalAlpha = alpha;
      const g = c.createRadialGradient(0, 0, 0, 0, 0, 1);
      g.addColorStop(0, col);
      g.addColorStop(0.32, col + "78");
      g.addColorStop(1, col + "00");
      c.fillStyle = g;
      c.fillRect(-1, -1, 2, 2);
      c.restore();
    }
    function strahl(x, y, z, end, b, col, alpha) {
      const g = c.createLinearGradient(x, y, z, end);
      g.addColorStop(0, col);
      g.addColorStop(1, col + "00");
      c.save();
      c.globalAlpha = alpha;
      c.fillStyle = g;
      c.beginPath();
      c.moveTo(x - b * 0.19, y);
      c.lineTo(x + b * 0.19, y);
      c.lineTo(z + b, end);
      c.lineTo(z - b, end);
      c.fill();
      c.restore();
    }
    const x = 256 + seite * 157;
    if (name === "traumhaus") {
      // Einmal weich auslaufende Lichtfächer in die vorhandene Textur malen.
      schein(401, 3, 185, 151, "#fff0cb", .45);
      schein(386, 4, 80, 86, "#ffe1a3", .38);
      for (const [start, drift, radius, laenge, alpha] of [
        [317,-173,27,188,.10],[351,-140,34,218,.16],[368,-131,9,166,.10],
        [402,-106,39,237,.22],[417,-92,15,210,.09],[465,-71,47,188,.16]
      ]) {
        for(let y=0;y<laenge;y++){
          const q=y/laenge,mitte=start+q*drift,b=radius*(.46+q*1.4);
          const g=c.createLinearGradient(mitte-b,0,mitte+b,0);
          g.addColorStop(0,"#ffd99c00");g.addColorStop(.5,"#fff2cf");g.addColorStop(1,"#ffe6be00");
          c.globalAlpha=alpha*(1-q)*(1-q)*(1+q*2);c.fillStyle=g;c.fillRect(mitte-b,y,2*b,1);
        }
      }
      c.globalAlpha=1;
    } else
    if (["morgen", "wald", "fenster", "ruine", "krypta"].includes(typ)) {
      schein(x, 6, 181, 153, kalt, 0.52);
      const n = typ === "fenster" ? 4 : typ === "wald" ? 46 : 19;
      for (let i = 0; i < n; i++) {
        const a = typ === "fenster" ? i * 31 - 50 : (rnd() - 0.5) * 148;
        strahl(
          x + a,
          -5,
          x + a * 1.8 - seite * 98,
          139 + 90 * rnd(),
          typ === "fenster" ? 22 : 2 + rnd() * 10,
          kalt,
          typ === "fenster" ? 0.23 : 0.04 + rnd() * 0.16,
        );
      }
      if (typ === "krypta" || typ === "ruine")
        schein(75, 140, 128, 78, warm, 0.42);
      if (typ === "morgen") schein(263, 85, 302, 33, warm, 0.22);
    } else if (typ === "polar" || typ === "rauch") {
      for (let i = 0; i < 512; i += 2) {
        const y =
          typ === "polar"
            ? 57 + 24 * Math.sin(i * 0.022) + 9 * Math.cos(i * 0.054)
            : 109 + 13 * Math.sin(i * 0.013);
        schein(
          i,
          y,
          typ === "polar" ? 5 : 31,
          12 + rnd() * 64,
          i < 247 ? warm : kalt,
          typ === "polar" ? 0.12 : 0.017,
        );
      }
    } else if (typ === "show" || typ === "konzert" || typ === "prisma") {
      for (let j = 0; j < 2; j++) {
        const a = j ? 434 : 78,
          col = j ? warm : kalt;
        const top = typ === "konzert" ? 0 : 113;
        schein(a, top, 116, 86, col, 0.53);
        for (let i = -2; i <= 2; i++)
          strahl(a, top, a + i * 74, top ? -8 : 176, 18, col, 0.19);
        if (typ === "prisma")
          for (let i = 0; i < 4; i++)
            schein(
              a,
              82 + i * 2,
              106,
              2,
              ["#f35b9e", "#fbc337", "#74d2ff", "#b699ff"][i],
              0.38,
            );
      }
    } else {
      for (let j = 0; j < 2; j++) {
        const a = j ? 450 : 62,
          col = j ? kalt : warm;
        schein(a, 98, 150, 128, col, 0.38);
        if (typ === "tunnel" || typ === "reaktor")
          for (let i = 0; i < 14; i++) {
            const y = 50 + rnd() * 111;
            strahl(a, y, 256, 119, 1 + rnd() * 4, col, 0.23);
            schein(a, y, 42, 2, col, 0.38);
          }
        if (typ === "schild")
          for (let i = 0; i < 8; i++) schein(a, 25 + 19 * i, 35, 8, col, 0.22);
        if (typ === "elemente")
          for (let i = 0; i < 42; i++)
            schein(a + 60 * rnd() - 30, 34 + 154 * rnd(), 2, 8, col, 0.28);
      }
    }
    // Zweite, schwächere Streuung um die Lichtkerne direkt in die Textur backen.
    // Die Mitte bleibt klar, die Ränder bekommen Farbtiefe ohne zusätzlichen Renderpass.
    const weich = document.createElement("canvas");
    weich.width=64; weich.height=32;
    weich.getContext("2d").drawImage(canvas,0,0,64,32);
    c.save();
    c.globalCompositeOperation="lighter";
    c.globalAlpha=0.26;
    c.drawImage(weich,-5,-3,522,262);
    c.restore();
    const tex = new T.CanvasTexture(canvas);
    tex.premultiplyAlpha = true;
    const mat = new T.ShaderMaterial({
      uniforms: {
        bild: { value: tex },
        kraft: { value: kraft },
        distanz: { value: tiefe },
        versatz: { value: 0 },
      },
      transparent: true,
      depthWrite: false,
      blending: T.AdditiveBlending,
      vertexShader: `uniform float distanz,versatz; varying vec2 st;
       void main(){st=vec2(.06+.88*uv.x+versatz,uv.y);
       vec4 z=projectionMatrix*vec4(0.,0.,-distanz,1.);
       gl_Position=vec4(position.xy,z.z/z.w,1.);}`,
      fragmentShader: `uniform sampler2D bild; uniform float kraft; varying vec2 st;
       void main(){gl_FragColor=vec4(texture2D(bild,st).rgb*kraft,1.);}`,
    });
    const licht = new T.Mesh(new T.PlaneGeometry(2, 2), mat);
    licht.name = "Lichtstrahlen " + typ;
    licht.frustumCulled = false;
    licht.renderOrder = -30;
    licht.raycast = () => {};
    let staerke = 1, last = 0,
      slow = 0;
    licht.onBeforeRender = (renderer, s, camera) => {
      const now = performance.now(),
        dt = now - last;
      if (dt > 4 && dt < 2500 && !document.hidden)
        slow = slow * 0.955 + (dt > 33 ? 0.045 : 0);
      last = now;
      mat.uniforms.versatz.value = 0.052 * camera.matrixWorld.elements[8];
      // Unter Last nur das normale Partikelfeld weiterzeichnen.
      // Sanft wechseln, auch wenn die Bildrate um den Grenzwert pendelt.
      const ziel = slow > 0.64 ? 0 : slow < 0.45 ? 1 : staerke;
      staerke += (ziel-staerke)*(1-Math.exp(-Math.min(100,dt)*0.009));
      mat.uniforms.kraft.value=kraft*staerke*(name==="traumhaus"?(window.traumSonne??0):1);
      licht.geometry.setDrawRange(0, staerke < 0.01 ? 0 : 6);
    };
    mat.addEventListener("dispose", () => tex.dispose());
    scene.add(licht);
  }
  // Nur die Auflösung der 3D-Szene ändern. Eingaben und Spielzeit bleiben unabhängig.
  window.AbanBildtakt = (renderer, puffer) => {
    if (!matchMedia("(pointer:coarse)").matches || !window.AbanSchaerfe)
      return () => {};
    const max = renderer.getPixelRatio();
    let vorher = 0;
    const takt = AbanSchaerfe(
      (wert) => {
        renderer.setPixelRatio(wert);
        puffer(wert);
      },
      { start: Math.min(max, 1.2), hoechstens: max },
    );
    return (now) => {
      const dt = now - vorher;
      if (!document.hidden && vorher && dt < 1000)
        takt(Math.min(0.19, dt / 1000));
      vorher = now;
    };
  };
  // Lichtprojektion auf den Oberflächen. Gleiche Weltkoordinaten für Boden,
  // Figuren und Instanzen, keine zusätzlichen Renderdurchläufe.
  const plaene = {
    // Motiv, Breite in Welteinheiten, Licht, Schatten, Stärke, Drift
    menschheit: ["wolken", 22, "fff0b4", "7188bc", .21, .035],
    minigolf: ["wolken", 14, "fff4ce", "6993c4", .19, .023],
    versteck: ["laub", 8, "ffe7aa", "625a97", .18, .032],
    "neon-wildnis": ["laub", 12, "eeff9a", "356385", .30, .045],
    "neon-park": ["kegel", 18, "ffe685", "af459d", .24, .12],
    "neon-racer": ["tor", 22, "52faff", "ff4677", .27, .18],
    "neon-flug": ["polar", 55, "65edff", "af69fa", .31, .1],
    "neon-realm": ["polar", 15, "ac8fff", "52dfc6", .24, .06],
    "neon-survivor": ["bruch", 20, "ff8227", "57316c", .34, .072],
    "neon-dungeon": ["glut", 5, "ff9c37", "413b89", .32, .17],
    "neon-jump": ["polar", 9, "fc90d5", "69dcff", .21, .09],
    "neon-jump-kampagne": ["kegel", 10, "ff73cc", "788bff", .24, .15],
    "tempel-kampagne": ["wasser", 6, "ffec99", "228b88", .25, .07],
    "neon-zusammen": ["wasser", 4, "5feaff", "f66930", .27, .053],
    "nexus-wacht": ["radar", 14, "7df9ff", "614d94", .25, .09],
    "prisma-rallye": ["tor", 18, "ffd175", "ff67bf", .22, .045],
    // Traumhaus besitzt bereits bewegte Wolkenschatten im Gelände.
    lebenspfad: ["laub", 13, "fff1b5", "b18798", .19, .02],
    "city-empire": ["fenster", 10, "ffd09c", "7d7bc4", .18, .013],
    schnippkick: ["kegel", 560, "e5fffb", "5978b3", .18, .065]
  };
  // s beschreibt den Schatten, h das Streiflicht.
  const muster = {
    wolken: `float n=sin(p.x+t+sin(p.y*1.7))+.6*cos(p.y-t*.7)+.33*sin(2.1*p.x+p.y+t);
      s=smoothstep(-.25,1.45,n);h=.38*(1.-s);`,
    laub: `p+=.28*sin(p.yx+t);
      float n=sin(p.x*2.+sin(p.y*3.))+cos(3.*p.y-t)+.55*sin(dot(p,vec2(6.,7.))+t);
      s=smoothstep(-.7,.74,n);h=.72*smoothstep(.5,1.4,-n);`,
    kegel: `vec2 a=p-vec2(2.2*sin(t),1.7*cos(.71*t));
      vec2 b=p.yx+vec2(1.9*cos(.64*t),2.*sin(.8*t));
      h=max(0.,1.-min(dot(a,a),dot(b,b))*.22); h*=h;s=.36*(1.-h);`,
    tor: `float u=cos(p.y+.34*p.x+t);
      h=smoothstep(.83,.98,u);s=smoothstep(.85,.98,-u);`,
    polar: `float u=sin(.8*p.x+.54*p.y+t+sin(p.y*.65-t));
      h=smoothstep(.2,.97,u);s=smoothstep(.3,.99,-u);`,
    bruch: `float n=abs(sin(p.x+sin(p.y*2.))+cos(p.y+.5*sin(p.x*3.)));
      h=(1.-smoothstep(.0,.115,n))*(.65+.35*sin(t+p.y));s=.47*smoothstep(.2,1.6,n);`,
    glut: `float u=sin(p.y)+cos(p.x);
      h=smoothstep(.35,2.,u)*(.78+.16*sin(t*3.+p.y)+.06*sin(t*7.));s=.6*smoothstep(.0,1.8,-u);`,
    wasser: `vec2 q=sin(p*1.5+sin(p.yx+t)+t*.51);
      float n=abs(q.x+q.y); h=.83*(1.-smoothstep(0.,.28,n));s=.46*smoothstep(.25,1.6,n);`,
    radar: `float r=length(p);h=smoothstep(.86,1.,cos(2.*r-t*2.));s=.46*(1.-h);`,
    fenster: `vec2 g=abs(fract((p+vec2(t,0.))*.16)-.5);
      h=smoothstep(.06,.1,g.x)*(1.-smoothstep(.32,.42,max(g.x,g.y)));s=.5*(1.-h);`
  };
  const eingerichtet=new WeakSet();
  function projektion(T,name){
    const lib=T?.ShaderLib;
    if(!lib || eingerichtet.has(lib) || !plaene[name] || navigator.connection?.saveData) return;
    eingerichtet.add(lib);
    const [art,breite,warm,kalt,staerke,drift]=plaene[name];
    const farbe=hex=>"vec3("+hex.match(/../g).map(x=>(parseInt(x,16)/255).toFixed(3)).join(",")+")";
    const ruhig=matchMedia("(prefers-reduced-motion: reduce)");
    if((navigator.deviceMemory||8)<=2)return;
    // Three kopiert Vektoren beim Kompilieren. Dieses gemeinsame Wertepaar
    // wird nur bei einem echten Bild gelesen, auch bei pausierten Spielen.
    const zeit={get x(){return ruhig.matches?0:(document.timeline?.currentTime??performance.now())*.001}, y:drift*6.283};
    const materialien=["lambert","phong","standard","physical"];
    if(name==="schnippkick")materialien.push("basic"); // Spielfeld mit gebackener Rasentextur
    for(const typ of materialien){
      const shader=lib[typ];
      if(!shader || shader.uniforms.abanZeit || !shader.vertexShader.includes("#include <project_vertex>") ||
          !shader.fragmentShader.includes("#include <tonemapping_fragment>"))continue;
      shader.uniforms.abanZeit={value:zeit};
      shader.vertexShader="varying vec2 abanOrt;\n"+shader.vertexShader.replace("#include <project_vertex>",`
        #include <project_vertex>
        vec4 ortAban=vec4(transformed,1.);
        #ifdef USE_INSTANCING
          ortAban=instanceMatrix*ortAban;
        #endif
        ortAban=modelMatrix*ortAban;
        abanOrt=vec2(ortAban.x+.32*ortAban.z+.38*ortAban.y,ortAban.z-.32*ortAban.x+.19*ortAban.y)*${(6.283/breite).toFixed(6)};
      `);
      shader.fragmentShader="varying vec2 abanOrt;\nuniform vec2 abanZeit;\n"+shader.fragmentShader.replace("#include <tonemapping_fragment>",`
        {
          vec2 p=abanOrt;
          float t=abanZeit.x*abanZeit.y;
          float s=0.,h=0.;
          ${muster[art]}
          vec3 schatten=${farbe(kalt)};
          vec3 licht=${farbe(warm)};
          gl_FragColor.rgb+=${staerke}*(h*licht*(gl_FragColor.rgb+.14)+s*((schatten-1.)*gl_FragColor.rgb+.065*schatten));
        }
        #include <tonemapping_fragment>
      `);
    }
  }
  const ort=document.currentScript?.dataset.ort;
  if(ort)projektion(window.THREE,ort);
  window.AbanLicht = (T, scene, name) => {
    projektion(T,name);
    if (
      matchMedia("(prefers-reduced-motion: reduce)").matches ||
      navigator.connection?.saveData
    )
      return;
    if (!welten[name]) return;
    if (lichtplan[name]) luft(T, scene, name);
    const [motiv, a, b, r, size, v, wind, alpha] = welten[name];
    const solid = ["blatt", "bluete", "band"].includes(motiv);
    const sprite = document.createElement("canvas");
    sprite.width = sprite.height = 64;
    const g = sprite.getContext("2d");
    if (!solid) {
      const glow = g.createRadialGradient(32, 32, 2, 32, 32, 32);
      glow.addColorStop(0, "#ffffff99");
      glow.addColorStop(1, "#ffffff00");
      g.fillStyle = glow;
      g.fillRect(0, 0, 64, 64);
    }
    g.fillStyle = "#fff";
    g.fill(new Path2D(motive[motiv]), "evenodd");
    // Geäder im Gegenlicht, ein heller Saum und eine Schattenkante für Blätter.
    if (solid) {
      g.globalCompositeOperation = "source-atop";
      const licht = g.createLinearGradient(6, 5, 46, 56);
      licht.addColorStop(0, "#fff");
      licht.addColorStop(0.54, "#fff0");
      licht.addColorStop(1, "#42263cab");
      g.fillStyle = licht;
      g.fillRect(0, 0, 64, 64);
      if (motiv === "blatt") {
        g.strokeStyle = "#7345228c";
        g.lineWidth = 2;
        g.stroke(
          new Path2D(
            "M14 50L49 17M24 40L24 23M34 31L36 14M24 40L42 38M35 30L49 29",
          ),
        );
      }
    }
    // Bewegungsmuster im vorhandenen Shader, ohne zusätzliche Zeichenaufrufe.
    const bewegung = {
      "neon-park":[3.2,.55,.8], "neon-wildnis":[2.1,.42,1.1],
      "neon-dungeon":[.8,1.6,1.5], "neon-survivor":[1.2,2.5,2.4],
      "neon-zusammen":[2.6,.9,-1.3], "neon-realm":[3,.3,1.4],
      "neon-racer":[.3,.2,0], "prisma-rallye":[.7,.6,.3],
      "neon-jump":[1.4,1.8,1], "neon-jump-kampagne":[.7,2.1,-.6],
      "tempel-kampagne":[2.2,.6,.5], "nexus-wacht":[1.8,1.4,1.8],
      menschheit:[1.3,.5,.25], lebenspfad:[2.9,.4,-.7], traumhaus:[.8,.3,.5],
    };
    const mobil = matchMedia("(pointer:coarse)").matches;
    const n = mobil ? 128 : 256;
    const pos = new Float32Array(n * 3);
    for (let i = 0; i < pos.length; i++)
      pos[i] = (i * 0.754877666 + Math.sin(i * 37) * 0.43 + 1) % 1;
    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.BufferAttribute(pos, 3));
    const map = new T.CanvasTexture(sprite);
    const mat = new T.ShaderMaterial({
      uniforms: {
        zeit: { value: 0 },
        bahn: { value: new T.Vector3(...(bewegung[name] || [1.9,.48,1])) },
        radius: { value: r },
        tempo: { value: new T.Vector2(wind, v) },
        groesse: { value: size },
        hell: { value: alpha },
        puls: { value: 0 },
        tinte: { value: new T.Color(a) },
        gold: { value: new T.Color(b) },
        bild: { value: map },
        pixel: { value: 1 },
        papier: { value: solid ? 1 : 0 },
        stroemung: { value: ["neon-racer","prisma-rallye"].includes(name) ? 1 : 0 },
        aufwind: { value: ["neon-survivor","neon-dungeon","menschheit"].includes(name) ? 1 : 0 },
      },
      transparent: true,
      depthWrite: false,
      blending: solid ? T.NormalBlending : T.AdditiveBlending,
      vertexShader: `
   uniform float zeit,radius,groesse,hell,pixel,papier,stroemung,aufwind,puls;
   uniform vec2 tempo;
   uniform vec3 tinte,gold,bahn;
   varying vec4 farbe;
   varying vec2 dreh;
   varying vec2 form;
   void main(){
    float phase=position.z*37.+zeit*(.68+position.x);
    vec3 p=position*radius;
    p.xy+=tempo*zeit*(.6+.7*position.z);
    // Unterschiedliche Windgeschwindigkeit und Wirbel je nach Höhe.
    float welle=sin(position.y*11.+zeit*.73+position.z*8.);
    p.x+=(sin(phase)*bahn.x+welle*.8)*groesse;
    p.z+=cos(phase*.7)*groesse*1.55*bahn.z;
    p.y+=sin(phase*1.7)*groesse*bahn.y;
    // Fahrtwind, ungleichmäßiger Auftrieb über Feuer und Böen in den Blättern.
    p.z+=stroemung*zeit*radius*(.29+.18*position.y);
    p.x+=groesse*(papier*1.7+aufwind*.95)*sin(.85*zeit+p.y*.31);
    p.y+=aufwind*groesse*sin(phase*2.+p.z);
    vec3 delta=mod(p-cameraPosition,radius)-radius*.5;
    vec4 eye=viewMatrix*vec4(cameraPosition+delta,1.);
    float dist=length(delta)/radius;
    float fade=smoothstep(.06,.17,dist)*(1.-smoothstep(.35,.5,dist));
    farbe=vec4(mix(tinte,gold,position.y),hell*fade*(.78+.22*cos(phase)));
    float staub=step(.65,position.x);
    float kippen=.5+.5*cos(phase*2.3);
    form=vec2(staub,mix(1.,1.05+1.95*kippen,papier));
    float angle=phase*.61+sin(phase)*.75;
    if(stroemung>.5 && length(eye.xy)>.001) angle=atan(eye.y,eye.x)-1.5708;
    form.y+=stroemung*1.5;
    // Warme Funken glühen kurz auf und kühlen mit der Höhe ab.
    farbe.rgb*=1.+aufwind*.38*max(0.,sin(phase*3.));
    farbe.a*=1.-.36*smoothstep(.22,.5,dist);
    farbe.a*=mix(mix(.64,1.,kippen),.73,staub);
    dreh=vec2(cos(angle),sin(angle));
    // Ein kurzer Lichtimpuls wandert vom Zentrum über die vorhandenen Partikel.
    float woge=puls*max(0.,1.-abs(dist*3.-1.5*(1.-puls))*3.);
    farbe.rgb=mix(farbe.rgb,gold+vec3(.48),woge);
    farbe.a=min(1.,farbe.a*(1.+1.8*woge));
    eye.xy*=1.+.12*woge;
    gl_Position=projectionMatrix*eye;
    gl_PointSize=clamp(mix(1.22,.63,staub)*pixel*groesse*projectionMatrix[1][1]/max(.1,-eye.z),1.,36.);
   }`,
      fragmentShader: `
   uniform sampler2D bild;
   varying vec4 farbe;
   varying vec2 dreh;
   varying vec2 form;
   void main(){
    vec2 uv=mat2(dreh.x,dreh.y,-dreh.y,dreh.x)*(gl_PointCoord-.5)+.5;
    vec2 q=gl_PointCoord-.5;
    float r2=dot(q,q);
    float glow=max(0.,1.-r2*4.);
    if(form.x>.5){
      gl_FragColor=vec4(mix(farbe.rgb,vec3(1.),.42),farbe.a*glow*glow);
    }else{
      uv.x=(uv.x-.5)*form.y+.5;
      vec4 motivFarbe=texture2D(bild,clamp(uv,0.,1.));
      float licht=glow*glow*.21;
      gl_FragColor=vec4(farbe.rgb*mix(vec3(1.),motivFarbe.rgb,motivFarbe.a),farbe.a*max(licht,motivFarbe.a));
    }
   }`,
    });
    mat.addEventListener("dispose", () => map.dispose());
    const partikel = new T.Points(geo, mat);
    partikel.name = "Licht · " + motiv;
    partikel.frustumCulled = false;
    let vorher = 0, last = 0, budget = n;
    partikel.onBeforeRender = (renderer) => {
      const jetzt = performance.now();
      const dt=jetzt-vorher;
      if(mobil && dt>5 && dt<500 && !document.hidden){
        last=last*.96+(dt > 36 ? .04 : 0);
        const ziel=last>.6?48:last<.22?n:budget;
        if(budget!==ziel){
          budget+=Math.sign(ziel-budget);
          geo.setDrawRange(0,budget);
        }
      }
      mat.uniforms.puls.value = window.Sternpass?.impuls() || 0;
      mat.uniforms.zeit.value += Math.min(0.05, (jetzt - vorher) * 0.001);
      vorher = jetzt;
      mat.uniforms.pixel.value =
        (renderer.getRenderTarget()?.height || renderer.domElement.height) *
        0.5;
    };
    scene.add(partikel);
  };
})();
