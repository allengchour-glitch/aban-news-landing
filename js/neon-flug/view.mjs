import {
  FlightMotion,
  EFFECT_LIMIT,
  TRAIL_LIMIT,
  cameraOffset,
} from "./motion.mjs";
import { AdaptiveScale } from "./timing.mjs?v=ee99b5d9a1ea";
import {
  LEVELS,
  eventsFor,
  duration,
  eventX,
  clamp,
  LANE_WIDTH,
  MAX_SHOTS,
} from "./core.mjs?v=804ee8b3473c";
const T = window.THREE;
function mesh(g, m, x = 0, y = 0, z = 0) {
  const a = new T.Mesh(g, m);
  a.position.set(x, y, z);
  return a;
}
// Statische Teile mit gleichem Material in einen Zeichenauftrag zusammenfassen.
export function compact(group) {
  for (const child of group.children.slice()) if (child.isGroup) compact(child);
  const batches = new Map(),
    originals = new Set();
  for (const child of group.children.slice()) {
    if (!child.isMesh || child.name || Array.isArray(child.material)) continue;
    child.updateMatrix();
    const g = (
      child.geometry.index
        ? child.geometry.toNonIndexed()
        : child.geometry.clone()
    ).applyMatrix4(child.matrix);
    if (!batches.has(child.material)) batches.set(child.material, []);
    batches.get(child.material).push(g);
    originals.add(child.geometry);
    group.remove(child);
  }
  for (const [material, parts] of batches) {
    const combined = new T.BufferGeometry();
    for (const name of ["position", "normal", "uv"]) {
      if (!parts.every((g) => g.attributes[name])) continue;
      const size = parts[0].attributes[name].itemSize,
        data = new Float32Array(
          parts.reduce((n, g) => n + g.attributes[name].array.length, 0),
        );
      let at = 0;
      for (const g of parts) {
        data.set(g.attributes[name].array, at);
        at += g.attributes[name].array.length;
      }
      combined.setAttribute(name, new T.BufferAttribute(data, size));
    }
    combined.computeBoundingSphere();
    const item = mesh(combined, material);
    item.name = "staticBatch";
    group.add(item);
    for (const g of parts) g.dispose();
  }
  for (const g of originals) g.dispose();
}
export function glowTexture() {
  const c = document.createElement("canvas");
  c.width = c.height = 128;
  const x = c.getContext("2d"),
    g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  g.addColorStop(0, "#fff");
  g.addColorStop(0.12, "#ffffffcc");
  g.addColorStop(0.4, "#ffffff35");
  g.addColorStop(1, "#fff0");
  x.fillStyle = g;
  x.fillRect(0, 0, 128, 128);
  return new T.CanvasTexture(c);
}
function hullGeometry() {
  const s = new T.Shape();
  [
    [-0.13, -2.3],
    [-0.46, -0.7],
    [-2.25, 0.9],
    [-2.15, 1.35],
    [-0.62, 0.8],
    [-0.42, 1.5],
    [0.42, 1.5],
    [0.62, 0.8],
    [2.15, 1.35],
    [2.25, 0.9],
    [0.46, -0.7],
    [0.13, -2.3],
  ].forEach(([x, y], i) => (i ? s.lineTo(x, y) : s.moveTo(x, y)));
  s.closePath();
  const g = new T.ExtrudeGeometry(s, {
    depth: 0.19,
    bevelEnabled: true,
    bevelSegments: 2,
    steps: 1,
    bevelSize: 0.09,
    bevelThickness: 0.08,
  });
  g.rotateX(Math.PI / 2);
  return g;
}
export function ship(color, tex) {
  const group = new T.Group(),
    white = new T.MeshStandardMaterial({
      color: 0x596c7c,
      metalness: 0.65,
      roughness: 0.27,
    }),
    dark = new T.MeshStandardMaterial({
      color: 0x16252e,
      metalness: 0.65,
      roughness: 0.28,
    }),
    accent = new T.MeshStandardMaterial({
      color,
      emissive: color,
      emissiveIntensity: 0.5,
      metalness: 0.3,
      roughness: 0.3,
    });
  group.add(mesh(hullGeometry(), white));
  const spine = mesh(new T.SphereGeometry(0.5, 20, 12), dark, 0, 0.13, -0.35);
  spine.scale.set(0.65, 0.5, 2.9);
  group.add(spine);
  const glass = mesh(
    new T.SphereGeometry(0.38, 24, 12),
    new T.MeshStandardMaterial({
      color: 0x244a60,
      emissive: 0x122b3d,
      metalness: 0.95,
      roughness: 0.12,
    }),
    0,
    0.32,
    -0.65,
  );
  glass.scale.set(0.8, 0.6, 1.8);
  group.add(glass);
  const stripe = new T.BoxGeometry(0.075, 0.04, 1.7);
  for (const sign of [-1, 1]) {
    group.add(mesh(stripe, accent, sign * 0.42, 0.16, -0.15));
    const wingStripe = mesh(
      new T.BoxGeometry(0.13, 0.05, 1.55),
      accent,
      sign * 1.2,
      0.16,
      0.7,
    );
    wingStripe.rotation.y = sign * -0.83;
    group.add(wingStripe);
    const engine = mesh(
      new T.CylinderGeometry(0.21, 0.27, 0.95, 12),
      dark,
      sign * 0.63,
      -0.1,
      0.85,
    );
    engine.rotation.x = Math.PI / 2;
    group.add(engine);
    const nozzle = mesh(
      new T.TorusGeometry(0.19, 0.045, 6, 16),
      accent,
      sign * 0.63,
      -0.1,
      1.37,
    );
    group.add(nozzle);
    const flame = mesh(
      new T.ConeGeometry(0.15, 1.6, 12),
      new T.MeshBasicMaterial({ color, transparent: true, opacity: 0.8 }),
      sign * 0.63,
      -0.1,
      2.1,
    );
    flame.rotation.x = Math.PI / 2;
    flame.name = "flame";
    group.add(flame);
    const sprite = new T.Sprite(
      new T.SpriteMaterial({
        map: tex,
        color,
        transparent: true,
        blending: T.AdditiveBlending,
        depthWrite: false,
      }),
    );
    sprite.position.set(sign * 0.63, -0.1, 1.6);
    sprite.scale.set(2.6, 2.6, 1);
    sprite.name = "engineGlow";
    group.add(sprite);
    const fin = mesh(
      new T.BoxGeometry(0.07, 0.5, 0.7),
      accent,
      sign * 0.75,
      0.21,
      1,
    );
    fin.rotation.z = sign * -0.35;
    group.add(fin);
  }
  for (let i = 0; i < 4; i++)
    group.add(
      mesh(new T.BoxGeometry(0.37, 0.03, 0.04), dark, 0, 0.21, 0.35 + i * 0.16),
    );
  // Panzerplatten, Kühlrippen und gelenkte Flügelspitzen.
  const panel = new T.MeshStandardMaterial({
    color: 0x283442,
    roughness: 0.38,
    metalness: 0.62,
  });
  const ember = new T.MeshBasicMaterial({ color: 0xff8d43 });
  for (const d of [-1, 1]) {
    const slab = (x, y, z, w, h, l, m, angle = 0) => {
      const obj = mesh(new T.BoxGeometry(w, h, l), m, d * x, y, z);
      obj.rotation.y = d * angle;
      group.add(obj);
      return obj;
    };
    slab(1.37, 0.102, 0.45, 1.95, 0.045, 0.26, panel, -0.73);
    slab(1.35, 0.13, 0.48, 1.64, 0.026, 0.044, accent, -0.73);
    slab(1.49, 0.069, 0.99, 1.26, 0.12, 0.18, dark, -0.35);
    slab(1.47, 0.09, 1.09, 1.06, 0.085, 0.042, accent, -0.35);
    slab(2.12, 0.065, 0.81, 0.14, 0.21, 1.26, panel);
    slab(2.12, 0.094, 0.15, 0.055, 0.074, 0.76, dark);
    slab(2.12, 0.08, 1.45, 0.096, 0.075, 0.062, ember);
    slab(0.68, 0.18, 0.57, 0.46, 0.22, 1.26, panel);
    slab(0.68, 0.28, 0.78, 0.37, 0.08, 0.81, dark);
    for (let j = 0; j < 7; j++)
      slab(
        0.68,
        0.336,
        0.42 + j * 0.106,
        0.33,
        0.036,
        0.042,
        j % 3 ? white : accent,
      );
    for (let j = 0; j < 4; j++) {
      const collar = mesh(
        new T.TorusGeometry(0.23 + j * 0.009, 0.025, 6, 16),
        j === 3 ? white : panel,
        d * 0.63,
        -0.1,
        1.04 + j * 0.085,
      );
      group.add(collar);
    }
    slab(0.94, 0.4, 1.05, 0.072, 0.77, 0.52, panel).rotation.z = -d * 0.47;
    slab(1.107, 0.72, 1.06, 0.088, 0.055, 0.54, accent).rotation.z = -d * 0.47;
  }
  for (let j = 0; j < 5; j++)
    group.add(
      mesh(
        new T.BoxGeometry(0.4, 0.04, 0.06),
        j % 2 ? panel : dark,
        0,
        0.39 - j * 0.026,
        0.17 + j * 0.154,
      ),
    );
  const guard = mesh(
    new T.SphereGeometry(2.5, 16, 8),
    new T.MeshBasicMaterial({
      color,
      wireframe: true,
      transparent: true,
      opacity: 0.08,
      depthWrite: false,
    }),
    0,
    0,
    -0.15,
  );
  guard.scale.set(1, 0.25, 1.05);
  guard.name = "guard";
  guard.visible = false;
  group.add(guard);
  group.userData.color = color;
  compact(group);
  return group;
}
function terrain(seed, side) {
  const g = new T.PlaneGeometry(46, 240, 24, 80);
  g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i),
      edge = (x + 23) / 46;
    const ridge = Math.pow(side > 0 ? edge : 1 - edge, 1.7);
    const noise =
      Math.sin(x * 0.36 + seed) * Math.cos(z * 0.12 + seed) * 3 +
      Math.sin(z * 0.053 + x * 0.2) * 5 +
      Math.sin(x * 1.7 + z * 0.25) * 0.6;
    const h =
      -5 +
      ridge * (15 + noise) +
      Math.max(0, ridge - 0.2) * Math.abs(Math.sin(z * 0.07 + seed)) * 12;
    p.setY(i, h);
  }
  g.computeVertexNormals();
  return g;
}
export class FlightView {
  constructor(container, mode = "auto") {
    if (!T) throw Error("Three.js konnte nicht geladen werden.");
    this.container = container;
    this.renderer = new T.WebGLRenderer({
      antialias:
        mode === "high" || (mode === "auto" && !navigator.maxTouchPoints),
      powerPreference: "high-performance",
      alpha: true,
    });
    this.renderer.outputEncoding = T.sRGBEncoding;
    this.renderer.toneMapping = T.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 0.88;
    container.append(this.renderer.domElement);
    this.scene = new T.Scene();
    this.scene.fog = new T.FogExp2(0x29303c, 0.0065);
    this.camera = new T.PerspectiveCamera(70, 1, 0.15, 650);
    this.camera.position.set(0, 5, 14);
    this.tex = glowTexture();
    this.level = -1;
    this.low = false;
    this.reduced = false;
    this.warmed = false;
    this.clock = 0;
    this.travel = 0;
    this.local = 0;
    this.oldPositions = [-2, 2];
    this.effects = [];
    this.motion = new FlightMotion();
    this.scene.add(new T.HemisphereLight(0x809db6, 0x251a19, 0.65));
    this.sunLight = new T.DirectionalLight(0xffb67c, 1.3);
    this.sunLight.position.set(-28, 30, -65);
    this.scene.add(this.sunLight);
    this.rimLight = new T.DirectionalLight(0x9cdaff, 0.5);
    this.rimLight.position.set(15, 8, 12);
    this.scene.add(this.rimLight);
    this.skyUniforms = {
      top: { value: new T.Color(0x111c2e) },
      bottom: { value: new T.Color(0xc28860) },
      time: { value: 0 },
      mode: { value: 0 },
    };
    const skyMat = new T.ShaderMaterial({
      uniforms: this.skyUniforms,
      side: T.BackSide,
      depthWrite: false,
      vertexShader:
        "varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
      fragmentShader: `varying vec3 vP;uniform vec3 top;uniform vec3 bottom;uniform float time;uniform float mode;float hash(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1)),f.x),f.y);}void main(){vec3 d=normalize(vP);float h=clamp(d.y*1.5+.1,0.,1.);vec3 col=mix(bottom,top,pow(h,.55));vec2 uv=d.xz/(abs(d.y)+.25)*2.;float n=noise(uv+time*.001)*.55+noise(uv*2.)*.25+noise(uv*4.)*.13;float clouds=smoothstep(.45,.7,n)*smoothstep(.01,.25,d.y);col=mix(col,bottom*.7,clouds*.45);float sun=pow(max(dot(d,normalize(vec3(-.35,.13,-1.))),0.),350.);col+=vec3(1.,.68,.34)*sun*(1.-mode*.3);float stars=step(.998,hash(floor(d.xz/(abs(d.y)+.3)*600.)))*smoothstep(.15,.5,d.y)*mode;col+=stars*.5;gl_FragColor=vec4(col,1.);}`,
    });
    this.scene.add(mesh(new T.SphereGeometry(500, 32, 20), skyMat));
    this.terrain = [];
    this.rockMat = new T.MeshStandardMaterial({
      color: 0x242b32,
      roughness: 0.92,
      flatShading: true,
      metalness: 0.08,
    });
    this.rockMat.onBeforeCompile = (shader) => {
      shader.vertexShader =
        "varying vec3 vRock;\n" +
        shader.vertexShader.replace(
          "#include <begin_vertex>",
          "#include <begin_vertex>\nvRock=position;",
        );
      shader.fragmentShader =
        "varying vec3 vRock;\n" +
        shader.fragmentShader.replace(
          "#include <color_fragment>",
          "#include <color_fragment>\nfloat strata=sin(vRock.y*3.2+sin(vRock.z*.07)*1.2)*.09+sin(vRock.y*15.)*.035;float detail=sin(vRock.x*9.+sin(vRock.z*3.))*sin(vRock.z*12.)*.035;diffuseColor.rgb*=.85+strata+detail;",
        );
    };
    for (let j = 0; j < 3; j++) {
      const part = new T.Group();
      for (const side of [-1, 1]) {
        const a = mesh(
          terrain(4 + j * 7, side),
          this.rockMat,
          side * 44,
          -0.2,
          -120,
        );
        part.add(a);
      }
      this.scene.add(part);
      this.terrain.push(part);
    }
    this.waterUniforms = {
      time: { value: 0 },
      accent: { value: new T.Color(0xd69970) },
      base: { value: new T.Color(0x182d3a) },
    };
    this.water = new T.Mesh(
      new T.PlaneGeometry(42, 650, 1, 1),
      new T.ShaderMaterial({
        uniforms: this.waterUniforms,
        vertexShader:
          "varying vec2 vUv;void main(){vUv=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
        fragmentShader: `varying vec2 vUv;uniform float time;uniform vec3 accent;uniform vec3 base;void main(){float a=sin(vUv.y*1300.-time*8.+sin(vUv.x*50.)*2.);float b=sin(vUv.y*630.-time*4.+vUv.x*36.);float center=pow(max(0.,1.-abs(vUv.x-.38)*2.),5.);float shine=pow(max(0.,a*b),7.)*center;vec3 c=base+accent*shine*.4;float line=pow(max(0.,sin(vUv.x*230.+vUv.y*100.)),15.);gl_FragColor=vec4(c+line*.012,1.);}`,
      }),
    );
    this.water.rotation.x = -Math.PI / 2;
    this.water.position.set(0, -4.6, -280);
    this.scene.add(this.water);
    this.cliffs = [];
    const cliffGeo = new T.CylinderGeometry(0.65, 1, 1, 7, 10),
      cliffMat = new T.MeshStandardMaterial({
        color: 0x372d28,
        roughness: 0.94,
        flatShading: true,
      });
    const rockVertices = cliffGeo.attributes.position;
    for (let i = 0; i < rockVertices.count; i++) {
      const y = rockVertices.getY(i);
      const rough = 0.96 + Math.sin(y * 55) * 0.06;
      rockVertices.setX(i, rockVertices.getX(i) * rough);
      rockVertices.setZ(i, rockVertices.getZ(i) * rough);
    }
    cliffGeo.computeVertexNormals();
    this.cliffMat = cliffMat;
    this.cliffGeo = cliffGeo;
    new T.TextureLoader().load(
      "/assets/neon-flug/basalt-v1.webp",
      (texture) => {
        texture.encoding = T.sRGBEncoding;
        texture.wrapS = texture.wrapT = T.RepeatWrapping;
        texture.repeat.set(1.4, 5);
        texture.anisotropy = Math.min(
          4,
          this.renderer.capabilities.getMaxAnisotropy(),
        );
        cliffMat.color.set(0xb7afa2);
        cliffMat.map = texture;
        cliffMat.bumpMap = texture;
        cliffMat.bumpScale = 0.13;
        cliffMat.needsUpdate = true;
        const ground = texture.clone();
        ground.needsUpdate = true;
        ground.repeat.set(6, 20);
        this.rockMat.color.set(0x9b9b9b);
        this.rockMat.map = ground;
        this.rockMat.bumpMap = ground;
        this.rockMat.bumpScale = 0.2;
        this.rockMat.needsUpdate = true;
      },
    );
    for (let part = 0; part < 2; part++) {
      const rocks = new T.InstancedMesh(cliffGeo, cliffMat, 160);
      const dummy = new T.Object3D();
      for (let j = 0; j < 160; j++) {
        const side = j % 2 ? 1 : -1,
          along = Math.floor(j / 2);
        const height = 9 + Math.sin(along * 1.3) * 4 + ((along * 7) % 15);
        dummy.position.set(
          side * (22 + Math.sin(along * 0.7) * 2),
          height / 2 - 6,
          -along * 5,
        );
        dummy.scale.set(2.4 + ((along * 3) % 4), height, 3.8);
        dummy.rotation.set(0, along * 2.1, Math.sin(along) * 0.08);
        dummy.updateMatrix();
        rocks.setMatrixAt(j, dummy.matrix);
      }
      this.scene.add(rocks);
      this.cliffs.push(rocks);
    }
    this.props = [];
    const ruin = new T.MeshStandardMaterial({
      color: 0x1e2933,
      roughness: 0.85,
      metalness: 0.22,
    });
    const trim = new T.MeshStandardMaterial({
      color: 0xadeee6,
      emissive: 0x72c5c4,
      emissiveIntensity: 0.65,
    });
    this.propMatrix = new T.Object3D();
    this.propBatches = [
      new T.InstancedMesh(new T.BoxGeometry(1.8, 1, 2.4), ruin, 26),
      new T.InstancedMesh(new T.BoxGeometry(0.05, 1, 2.5), trim, 26),
      new T.InstancedMesh(new T.BoxGeometry(3, 0.7, 3.4), ruin, 26),
    ];
    for (const batch of this.propBatches) {
      batch.frustumCulled = false;
      this.scene.add(batch);
    }
    for (let i = 0; i < 26; i++)
      this.props.push({
        x: (i % 2 ? -1 : 1) * (19 + ((i * 7) % 9)),
        height: 8 + ((i * 13) % 19),
      });
    this.arch = new T.Group();
    const stone = new T.MeshStandardMaterial({
      color: 0x33424f,
      metalness: 0.5,
      roughness: 0.4,
    });
    const hoop = mesh(new T.TorusGeometry(24, 1.3, 6, 72), stone, 0, 15, -285);
    this.arch.add(hoop);
    const halo = mesh(
      new T.TorusGeometry(22.7, 0.18, 5, 96),
      trim,
      0,
      15,
      -285,
    );
    this.arch.add(halo);
    for (const side of [-1, 1])
      this.arch.add(
        mesh(new T.BoxGeometry(3, 25, 4), stone, side * 23, 2, -285),
      );
    this.scene.add(this.arch);
    this.landscape = this.scene.children.filter((obj) => !obj.isLight);
    this.ships = [ship(0x80e9e3, this.tex), ship(0xffab69, this.tex)];
    for (const a of this.ships) this.scene.add(a);
    const linkGeo = new T.BufferGeometry();
    linkGeo.setAttribute(
      "position",
      new T.BufferAttribute(new Float32Array(33 * 3), 3),
    );
    this.link = new T.Line(
      linkGeo,
      new T.LineBasicMaterial({
        color: 0x85e7dd,
        transparent: true,
        opacity: 0.5,
        blending: T.AdditiveBlending,
        depthWrite: false,
      }),
    );
    this.scene.add(this.link);
    this.trails = [];
    for (let i = 0; i < 2; i++) {
      const geom = new T.BufferGeometry(),
        pos = new Float32Array(TRAIL_LIMIT * 3),
        col = new Float32Array(TRAIL_LIMIT * 3);
      for (let j = 0; j < TRAIL_LIMIT; j++) {
        let c = new T.Color(i ? 0xffad71 : 0x7ce7ed).multiplyScalar(
          (1 - j / TRAIL_LIMIT) * 0.8,
        );
        c.toArray(col, j * 3);
        pos[j * 3 + 2] = 1 + j * 0.5;
      }
      geom.setAttribute("position", new T.BufferAttribute(pos, 3));
      geom.setAttribute("color", new T.BufferAttribute(col, 3));
      const trail = new T.Points(
        geom,
        new T.PointsMaterial({
          size: 0.55,
          map: this.tex,
          vertexColors: true,
          transparent: true,
          blending: T.AdditiveBlending,
          depthWrite: false,
        }),
      );
      this.scene.add(trail);
      this.trails.push(trail);
    }
    this.events = [];
    this.ringMat = new T.MeshStandardMaterial({
      color: 0x9e8d70,
      metalness: 0.75,
      roughness: 0.27,
    });
    this.ringGlow = new T.MeshBasicMaterial({ color: 0x98ebdf });
    this.bonusGlow = new T.MeshBasicMaterial({ color: 0xffd786 });
    this.hazardMat = new T.MeshStandardMaterial({
      color: 0x3a2834,
      emissive: 0x37151a,
      emissiveIntensity: 0.3,
      roughness: 0.5,
      metalness: 0.6,
    });
    this.warnMat = new T.MeshBasicMaterial({ color: 0xff7867 });
    const shotGeometry = new T.BoxGeometry(0.12, 0.12, 4);
    const shotMaterial = new T.MeshBasicMaterial({ color: 0xb4ffef });
    this.shots = Array.from({ length: MAX_SHOTS }, () => {
      const m = mesh(shotGeometry, shotMaterial);
      m.visible = false;
      this.scene.add(m);
      return m;
    });
    this.beacon = new T.Group();
    const beam = mesh(
      new T.CylinderGeometry(0.14, 0.8, 120, 20),
      new T.MeshBasicMaterial({
        color: 0xffd5a1,
        transparent: true,
        opacity: 0.3,
        blending: T.AdditiveBlending,
        depthWrite: false,
      }),
      0,
      40,
      0,
    );
    this.beacon.add(beam);
    for (let i = 0; i < 3; i++) {
      const r = mesh(
        new T.TorusGeometry(5 + i * 1.5, 0.12, 8, 64),
        trim,
        0,
        i * 2,
        0,
      );
      this.beacon.add(r);
    }
    this.scene.add(this.beacon);
    const pgeo = new T.BufferGeometry(),
      pp = new Float32Array(180 * 3);
    for (let i = 0; i < 180; i++) {
      pp[i * 3] = (Math.random() - 0.5) * 80;
      pp[i * 3 + 1] = Math.random() * 40;
      pp[i * 3 + 2] = -Math.random() * 300;
    }
    pgeo.setAttribute("position", new T.BufferAttribute(pp, 3));
    this.dust = new T.Points(
      pgeo,
      new T.PointsMaterial({
        map: this.tex,
        size: 0.12,
        color: 0xffdfbc,
        transparent: true,
        opacity: 0.7,
        depthWrite: false,
        blending: T.AdditiveBlending,
      }),
    );
    this.scene.add(this.dust);
    this.rain = new T.LineSegments(
      new T.BufferGeometry(),
      new T.LineBasicMaterial({
        color: 0x9fe2ed,
        transparent: true,
        opacity: 0.25,
      }),
    );
    const rp = new Float32Array(180 * 6);
    for (let i = 0; i < 180; i++) {
      const x = (Math.random() - 0.5) * 45,
        y = Math.random() * 40,
        z = -Math.random() * 100;
      rp.set([x, y, z, x - 0.6, y - 1.5, z + 0.3], i * 6);
    }
    this.rain.geometry.setAttribute("position", new T.BufferAttribute(rp, 3));
    this.scene.add(this.rain);
    this.setLevel(0);
    this.resize = () => {
      this.renderer.setSize(innerWidth, innerHeight);
      this.camera.aspect = innerWidth / innerHeight;
      this.camera.updateProjectionMatrix();
    };
    addEventListener("resize", this.resize);
    this.adaptive = new AdaptiveScale();
    this.quality("auto");
    this.resize();
  }
  quality(value) {
    this.qualityMode = value;
    this.adaptive.reset();
    this.low =
      value === "low" ||
      (value === "auto" &&
        (navigator.maxTouchPoints > 0 || navigator.hardwareConcurrency <= 4));
    this.baseRatio = Math.min(
      devicePixelRatio,
      value === "low" ? 0.8 : this.low ? 1.15 : 1.5,
    );
    this.renderer.setPixelRatio(this.baseRatio);
    this.dust.visible = !this.low;
  }
  setLevel(i, mode = "classic") {
    if (this.level === i && this.flightMode === mode) return;
    this.level = i;
    this.flightMode = mode;
    const l = LEVELS[i];
    this.scene.fog.color.set(l.fog);
    this.skyUniforms.top.value.set(l.sky);
    this.skyUniforms.bottom.value.set(
      i === 0 ? 0xbc8765 : i === 1 ? 0x426271 : 0x5f527c,
    );
    this.skyUniforms.mode.value = i === 2 ? 1 : 0;
    this.sunLight.color.set(l.accent);
    this.sunLight.intensity = i === 0 ? 1.3 : i === 1 ? 0.7 : 0.45;
    this.waterUniforms.accent.value.set(l.accent);
    this.rain.visible = i === 1;
    for (const g of this.events) {
      this.scene.remove(g);
      g.traverse((x) => {
        if (x.geometry) x.geometry.dispose();
        if (x.isSprite) x.material.dispose();
      });
    }
    this.events = [];
    for (const e of eventsFor({ level: i, mode })) {
      const g = new T.Group();
      if (e.type === "ring" || e.type === "duet") {
        g.add(mesh(new T.TorusGeometry(2, 0.11, 8, 40), this.ringMat));
        g.add(
          mesh(
            new T.TorusGeometry(1.85, 0.055, 6, 48),
            e.bonus ? this.bonusGlow : this.ringGlow,
          ),
        );
        const halo = new T.Sprite(
          new T.SpriteMaterial({
            map: this.tex,
            color: 0x72d4c5,
            transparent: true,
            opacity: 0.16,
            blending: T.AdditiveBlending,
            depthWrite: false,
          }),
        );
        halo.scale.set(6, 6, 1);
        g.add(halo);
        for (let j = 0; j < 4; j++) {
          const q = mesh(
            new T.BoxGeometry(0.3, 0.3, 0.22),
            this.ringMat,
            Math.cos((j * Math.PI) / 2) * 2,
            Math.sin((j * Math.PI) / 2) * 2,
            0,
          );
          q.rotation.z = (j * Math.PI) / 2;
          g.add(q);
        }
      } else if (e.core) {
        g.add(mesh(new T.SphereGeometry(2.4, 18, 12), this.warnMat));
        g.add(mesh(new T.TorusGeometry(3.4, 0.45, 6, 32), this.hazardMat));
        for (let i = 0; i < 12; i++) {
          const a = (i * Math.PI) / 6;
          const fin = mesh(
            new T.BoxGeometry(2.5, 1.6, 1.3),
            this.warnMat,
            4.6 * Math.cos(a),
            4.6 * Math.sin(a),
            0,
          );
          fin.rotation.z = a;
          g.add(fin);
        }
      } else if (e.type === "drone") {
        const hull = mesh(new T.OctahedronGeometry(1.5, 0), this.warnMat);
        hull.scale.y = 0.65;
        g.add(hull);
        for (const side of [-1, 1]) {
          const wing = mesh(
            new T.BoxGeometry(2.2, 0.45, 0.9),
            this.hazardMat,
            side * 1.3,
            0.28,
            0,
          );
          wing.rotation.z = side * 0.42;
          g.add(wing);
          g.add(
            mesh(
              new T.BoxGeometry(0.24, 1.3, 0.5),
              this.warnMat,
              side * 2,
              0.6,
              0,
            ),
          );
        }
        if (e.boss) g.scale.setScalar(1.85);
      } else if (e.type === "beam") {
        g.add(mesh(new T.BoxGeometry(0.6, 10, 0.6), this.warnMat));
        for (const y of [-5, 5])
          g.add(
            mesh(new T.BoxGeometry(3.5, 0.7, 0.8), this.hazardMat, 0, y, 0),
          );
      } else {
        g.add(
          mesh(
            new T.CylinderGeometry(1.1, 1.7, 3.4, 6),
            this.hazardMat,
            0,
            0,
            0,
          ),
        );
        for (let k = -2; k <= 2; k++) {
          const q = mesh(
            new T.TorusGeometry(1.35, 0.045, 4, 6),
            this.warnMat,
            0,
            k * 0.7,
            0,
          );
          q.rotation.x = Math.PI / 2;
          g.add(q);
        }
        g.add(mesh(new T.ConeGeometry(0.45, 0.65, 3), this.warnMat, 0, 1.7, 0));
      }
      if (e.type === "duet") {
        const pair = g.clone(true);
        for (const child of g.children) child.position.x -= LANE_WIDTH;
        for (const child of pair.children) child.position.x += LANE_WIDTH;
        g.add(pair);
      }
      compact(g);
      g.userData.event = e;
      this.scene.add(g);
      this.events.push(g);
    }
  }
  burst(x, color, y = 0, z = 0) {
    if (this.low || this.reduced) return;
    for (let i = 0; i < 12 && this.effects.length < EFFECT_LIMIT; i++) {
      const sprite = new T.Sprite(
        new T.SpriteMaterial({
          map: this.tex,
          color,
          transparent: true,
          blending: T.AdditiveBlending,
          depthWrite: false,
        }),
      );
      sprite.position.set(x, 0.7 + y, z);
      sprite.scale.setScalar(0.3);
      this.scene.add(sprite);
      this.effects.push({
        sprite,
        life: 1,
        vx: (Math.random() - 0.5) * 12,
        vy: (Math.random() - 0.5) * 10,
        vz: Math.random() * 10,
      });
    }
  }
  update(s, local, mode, dt) {
    if (this.qualityMode === "auto" && mode === "game") {
      const scale = this.adaptive.sample(dt);
      if (scale !== null) this.renderer.setPixelRatio(this.baseRatio * scale);
    }
    dt = s?.phase === "paused" ? 0 : clamp(dt, 0, 0.15);
    if (this.motion.run !== s?.runId || this.reduced) {
      for (const e of this.effects) {
        this.scene.remove(e.sprite);
        e.sprite.material.dispose();
      }
      this.effects.length = 0;
    }
    this.motion.update(s, dt, this.reduced, (...args) => this.burst(...args));
    this.clock += dt;
    this.local = local;
    this.setLevel(s?.level || 0, s?.mode || "classic");
    const playing =
      s &&
      ["playing", "paused", "result", "failed", "victory"].includes(s.phase);
    const space = playing && s.mode === "assault";
    for (const part of this.landscape) part.visible = !space;
    const tm = playing ? s.t : this.clock * 0.12;
    this.travel = tm * 22;
    this.skyUniforms.time.value = this.clock;
    this.waterUniforms.time.value = tm;
    const shift = this.travel % 240;
    for (let i = 0; i < 3; i++) this.terrain[i].position.z = shift - i * 240;
    this.cliffs.forEach(
      (g, i) => (g.position.z = (this.travel % 400) - i * 400),
    );
    this.props.forEach((p, i) => {
      const z = ((this.travel + i * 17) % 450) - 420,
        d = this.propMatrix;
      for (let part = 0; part < 3; part++) {
        d.position.set(
          p.x - (part === 1 ? 0.92 : 0),
          -4 + p.height * (part === 0 ? 0.5 : part === 1 ? 0.55 : 0.75),
          z,
        );
        d.scale.set(
          1,
          part === 0 ? p.height : part === 1 ? p.height * 0.7 : 1,
          1,
        );
        d.updateMatrix();
        this.propBatches[part].setMatrixAt(i, d.matrix);
      }
    });
    for (const batch of this.propBatches)
      batch.instanceMatrix.needsUpdate = true;
    this.arch.position.z = (this.travel * 0.25) % 100;
    this.dust.position.z = (this.clock * 2) % 30;
    this.events.forEach((g) => {
      const e = g.userData.event,
        z = -(e.t - tm) * 22;
      g.visible =
        playing &&
        z < 8 &&
        z >
          (e.core
            ? -255
            : e.type === "drone"
              ? -99
              : e.type === "beam"
                ? -68
                : -330) &&
        !s.collected.includes(e.id) &&
        !s.destroyed.includes(e.id);
      g.position.set(e.type === "duet" ? 0 : eventX(e, tm), 0.7 + e.y, z);
      if (e.type === "ring") g.rotation.z = this.reduced ? 0 : tm * 0.3 + e.id;
    });
    this.beacon.visible = playing && !space;
    this.beacon.position.set(0, -0.5, -Math.max(-20, (duration(s) - tm) * 22));
    this.beacon.rotation.y = this.reduced ? 0 : tm * 0.1;
    this.shots.forEach((m, i) => {
      const shot = s?.shots[i];
      m.visible = playing && !!shot;
      if (shot) m.position.set(shot.x, shot.y + 0.7, shot.z);
    });
    for (let i = 0; i < 2; i++) {
      const p = s?.players[i],
        g = this.ships[i],
        target = p ? p.x : i ? 2.7 : -2.7;
      const prev = g.position.x;
      g.position.x = target;
      g.position.y = 0.7 + (p?.y || 0);
      g.position.z = 0;
      g.rotation.z +=
        (clamp(
          ((g.position.x - prev) / Math.max(dt, 0.001)) * -0.024,
          -0.28,
          0.28,
        ) -
          g.rotation.z) *
        (1 - Math.exp(-dt * 9));
      g.rotation.x = this.reduced ? 0 : Math.sin(this.clock * 1.4) * 0.025;
      if (this.reduced) g.rotation.z = 0;
      g.visible = true;
      g.getObjectByName("guard").visible = !!p && p.hp > 0 && p.inv > 0;
      if (p && p.hp === 0 && !this.reduced) g.rotation.z = 0.6;
      const boost = p?.dash > 0 || s?.overdrive > 0;
      g.children.forEach((c) => {
        if (c.name === "flame") {
          c.scale.y = boost
            ? 2.4
            : this.reduced
              ? 1
              : 1 + Math.sin(this.clock * 24) * 0.12;
        }
        if (c.name === "engineGlow") c.scale.setScalar(boost ? 4 : 2.3);
      });
      const a = this.trails[i].geometry.attributes.position;
      const trail = this.motion.trails[i];
      for (let j = 0; j < TRAIL_LIMIT; j++) {
        const point = trail[Math.max(0, trail.length - 1 - j)];
        a.setXYZ(
          j,
          point?.x || 0,
          0.7 + (point?.y || 0),
          point ? 1.7 + (this.motion.time - point.t) * 18 : 0,
        );
      }
      a.needsUpdate = true;
      this.trails[i].geometry.setDrawRange(0, trail.length);
      this.trails[i].visible = playing && p?.hp > 0 && !this.reduced;
    }
    this.link.visible = playing && !!s;
    if (s) {
      const a = this.ships[0].position,
        b = this.ships[1].position,
        points = this.link.geometry.attributes.position;
      for (let j = 0; j < 33; j++) {
        const f = j / 32;
        points.setXYZ(
          j,
          a.x + (b.x - a.x) * f,
          a.y +
            (b.y - a.y) * f +
            Math.sin(f * Math.PI) *
              (this.reduced ? 0.35 : 0.35 + Math.sin(this.clock * 4) * 0.05),
          a.z + (b.z - a.z) * f,
        );
      }
      points.needsUpdate = true;
      const danger = s.players.some((p) => p.hp === 0);
      this.link.material.color.set(
        danger ? 0xff946b : s.overdrive > 0 ? 0xffd894 : 0x85e7dd,
      );
      this.link.material.opacity =
        s.overdrive > 0 ? 0.95 : 0.22 + (s.resonance || 0) * 0.005;
    }
    this.rain.visible = !space && this.level === 1 && !this.reduced;
    this.dust.visible = !this.low && !this.reduced;
    if (this.rain.visible) {
      this.rain.position.y = -(this.clock * 18) % 12;
      this.rain.position.z = (this.clock * 20) % 20;
    }
    for (let i = this.effects.length - 1; i >= 0; i--) {
      const e = this.effects[i];
      e.life -= dt;
      e.sprite.position.x += e.vx * dt;
      e.sprite.position.y += e.vy * dt;
      e.sprite.position.z += e.vz * dt;
      e.sprite.material.opacity = e.life;
      if (e.life <= 0) {
        this.scene.remove(e.sprite);
        e.sprite.material.dispose();
        this.effects.splice(i, 1);
      }
    }
    const x = s?.players[local]?.x || 0;
    const targetX = playing
      ? cameraOffset(x, innerWidth, innerHeight)
      : Math.sin(this.clock * 0.08) * 1.5;
    this.camera.position.x += (targetX - this.camera.position.x) * dt * 3;
    this.camera.position.y = playing ? 4.3 : 5.5;
    this.camera.position.z = playing ? 13 : 16;
    const dash = s?.players[local]?.dash > 0 || s?.overdrive > 0;
    const baseFov = Math.max(
      70,
      (2 *
        Math.atan(
          (Math.tan((35 * Math.PI) / 180) * 1.7) / (innerWidth / innerHeight),
        ) *
        180) /
        Math.PI,
    );
    this.boostFov =
      (this.boostFov || 0) +
      ((dash && !this.reduced ? 8 : 0) - (this.boostFov || 0)) *
        (1 - Math.exp(-dt * 5));
    this.camera.fov = Math.min(150, baseFov + this.boostFov);
    this.camera.updateProjectionMatrix();
    this.camera.lookAt(targetX * 0.5, 1.8, -35);
    if (mode === "briefing" && !this.warmed) {
      this.renderer.compile(this.scene, this.camera);
      this.warmed = true;
    }
    this.renderer.render(this.scene, this.camera);
  }
}
