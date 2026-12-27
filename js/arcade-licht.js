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
  window.AbanLicht = (T, scene, name) => {
    if (
      matchMedia("(prefers-reduced-motion: reduce)").matches ||
      navigator.connection?.saveData
    )
      return;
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
    const n = matchMedia("(pointer:coarse)").matches ? 128 : 256;
    const pos = new Float32Array(n * 3);
    for (let i = 0; i < pos.length; i++)
      pos[i] = (i * 0.754877666 + Math.sin(i * 37) * 0.43 + 1) % 1;
    const geo = new T.BufferGeometry();
    geo.setAttribute("position", new T.BufferAttribute(pos, 3));
    const map = new T.CanvasTexture(sprite);
    const mat = new T.ShaderMaterial({
      uniforms: {
        zeit: { value: 0 },
        radius: { value: r },
        tempo: { value: new T.Vector2(wind, v) },
        groesse: { value: size },
        hell: { value: alpha },
        tinte: { value: new T.Color(a) },
        gold: { value: new T.Color(b) },
        bild: { value: map },
        pixel: { value: 1 },
      },
      transparent: true,
      depthWrite: false,
      blending: solid ? T.NormalBlending : T.AdditiveBlending,
      vertexShader: `
   uniform float zeit,radius,groesse,hell,pixel;
   uniform vec2 tempo;
   uniform vec3 tinte,gold;
   varying vec4 farbe;
   varying vec2 dreh;
   void main(){
    float phase=position.z*37.+zeit*(.68+position.x);
    vec3 p=position*radius;
    p.xy+=tempo*zeit*(.6+.7*position.z);
    p.x+=sin(phase)*groesse*1.9;
    vec3 delta=mod(p-cameraPosition,radius)-radius*.5;
    vec4 eye=viewMatrix*vec4(cameraPosition+delta,1.);
    float dist=length(delta)/radius;
    float fade=smoothstep(.06,.17,dist)*(1.-smoothstep(.35,.5,dist));
    farbe=vec4(mix(tinte,gold,position.y),hell*fade*(.78+.22*cos(phase)));
    float angle=sin(phase)*.68;
    dreh=vec2(cos(angle),sin(angle));
    gl_Position=projectionMatrix*eye;
    gl_PointSize=clamp(pixel*groesse*projectionMatrix[1][1]/max(.1,-eye.z),1.,36.);
   }`,
      fragmentShader: `
   uniform sampler2D bild;
   varying vec4 farbe;
   varying vec2 dreh;
   void main(){
    vec2 uv=mat2(dreh.x,dreh.y,-dreh.y,dreh.x)*(gl_PointCoord-.5)+.5;
    gl_FragColor=farbe*texture2D(bild,uv);
   }`,
    });
    mat.addEventListener("dispose", () => map.dispose());
    const partikel = new T.Points(geo, mat);
    partikel.name = "Licht · " + motiv;
    partikel.frustumCulled = false;
    let vorher = 0;
    partikel.onBeforeRender = (renderer) => {
      const jetzt = performance.now();
      mat.uniforms.zeit.value += Math.min(0.05, (jetzt - vorher) * 0.001);
      vorher = jetzt;
      mat.uniforms.pixel.value =
        (renderer.getRenderTarget()?.height || renderer.domElement.height) *
        0.5;
    };
    scene.add(partikel);
  };
})();
