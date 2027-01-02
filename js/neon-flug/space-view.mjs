import { followCamera } from "./timing.mjs?v=ee99b5d9a1ea";
import {
  field,
  target,
  diff,
  len,
  right,
  obstruction,
} from "./space.mjs?v=3f9388df0744";
import { ship, glowTexture, compact } from "./view.mjs?v=506140f8b914";
const T = window.THREE;
const v = (p) => new T.Vector3(p.x, p.y, p.z);
const tau = 2 * Math.PI;
function random(seed) {
  return () =>
    (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
}
function mat(color) {
  return new T.MeshLambertMaterial({ color });
}
function hot(color) {
  return new T.MeshBasicMaterial({ color });
}
function mesh(root, geometry, material, x = 0, y = 0, z = 0) {
  const o = new T.Mesh(geometry, material);
  o.position.set(x, y, z);
  root.add(o);
  return o;
}
function box(root, m, x, y, z, w, h, d) {
  return mesh(root, new T.BoxGeometry(w, h, d), m, x, y, z);
}
function glow(root, tex, tint, size, x, y, z) {
  const o = new T.Sprite(
    new T.SpriteMaterial({
      color: tint,
      map: tex,
      transparent: true,
      depthWrite: false,
      blending: T.AdditiveBlending,
    }),
  );
  o.scale.set(size, size, 1);
  o.position.set(x, y, z);
  root.add(o);
  return o;
}
function surface(size, paint) {
  const c = document.createElement("canvas");
  c.width = c.height = size;
  paint(c.getContext("2d"), size);
  const m = new T.CanvasTexture(c);
  m.encoding = T.sRGBEncoding;
  m.wrapS = m.wrapT = T.RepeatWrapping;
  return m;
}
// Einmalig gebackene Staubbänder. Das zyklische Rauschfeld schließt am Meridian.
function nebula(g, n) {
  const rnd = random(5317);
  const grid = Float32Array.from({ length: 65536 }, () => rnd() - 0.5);
  function noise(x, y, period) {
    const i = Math.floor(x),
      j = Math.floor(y);
    const mask = Math.min(period, 256) - 1;
    const a = i & mask,
      b = (i + 1) & mask;
    const c = (j & 255) << 8,
      d = ((j + 1) & 255) << 8;
    let u = x - i,
      v = y - j;
    u *= u * (3 - 2 * u);
    v *= v * (3 - 2 * v);
    return (
      (grid[c + a] * (1 - u) + grid[c + b] * u) * (1 - v) +
      (grid[d + a] * (1 - u) + grid[d + b] * u) * v
    );
  }
  const image = g.createImageData(n, n),
    data = image.data;
  for (let x = 0; x < n; x++) {
    const u = x / n,
      ridge = 0.46 + 0.125 * Math.sin(tau * u * 2 + 0.55);
    for (let y = 0; y < n; y++) {
      const v = y / n,
        k = (y * n + x) * 4;
      data[k] = 3;
      data[k + 1] = 7;
      data[k + 2] = 19;
      data[k + 3] = 255;
      if (Math.abs(v - ridge) > 0.28) continue;
      const warp = noise(u * 16, v * 10, 16);
      const r = Math.abs(v - ridge + 0.093 * warp);
      let f = 0;
      for (let p = 32; p <= 1024; p *= 2)
        f += (noise(u * p + warp * 3, v * p * 0.6 + warp, p) * 32) / p;
      const mist = Math.max(0, 1 - r * 4.7) ** 2;
      const ridgeLight = Math.max(0, 1 - Math.abs(f + 0.09) * 6);
      const cloud = mist * Math.max(0, 0.5 + f + ridgeLight * 0.36);
      const heat = Math.max(0, Math.min(1, 0.5 + warp * 2 + f * 0.6));
      data[k] += cloud * (18 + 183 * heat);
      data[k + 1] += cloud * (84 + 24 * heat);
      data[k + 2] += cloud * (179 - 107 * heat);
    }
  }
  g.putImageData(image, 0, 0);
  for (let j = 0; j < 3400; j++) {
    const x = rnd() * n,
      y = rnd() * n,
      size = rnd() ** 8;
    g.fillStyle = j % 3 ? "#bdeeff88" : "#ffe1acaa";
    g.fillRect(x, y, 0.45 + size, 0.45 + size);
    if (size > 0.96) {
      g.fillStyle = "#bbddff44";
      g.fillRect(x - 3, y, 7, 1);
      g.fillRect(x, y - 2, 1, 5);
    }
  }
}

// Mehrere glühende Gasblasen bilden einen Feuerball mit dunklen Zwischenräumen.
function fireball(g, n) {
  const rnd = random(126);
  g.globalCompositeOperation = "lighter";
  for (let j = 0; j < 94; j++) {
    const angle = rnd() * tau,
      dist = Math.sqrt(rnd()) * 0.34 * n;
    const x = n * 0.5 + dist * Math.sin(angle),
      y = n * 0.5 + dist * Math.cos(angle);
    const r = n * (0.04 + 0.13 * rnd());
    const flame = g.createRadialGradient(x, y, 0, x, y, r);
    flame.addColorStop(0, "#ffefa5ca");
    flame.addColorStop(0.45, "#ff711794");
    flame.addColorStop(0.8, "#ae250732");
    flame.addColorStop(1, "#830d0000");
    g.fillStyle = flame;
    g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
}

function sky(scene, tex) {
  const rnd = random(324);
  const stars = new T.BufferGeometry(),
    verts = [],
    colors = [];
  for (let i = 0; i < 5900; i++) {
    const u = rnd() * tau,
      b = rnd() * 2 - 1,
      d = Math.sqrt(1 - b * b),
      l = 0.32 + rnd() * 0.65;
    verts.push(3500 * d * Math.cos(u), 3500 * b, 3500 * d * Math.sin(u));
    colors.push(l * 0.83, l * 0.92, l);
  }
  stars.setAttribute("position", new T.Float32BufferAttribute(verts, 3));
  stars.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
  scene.add(
    new T.Points(
      stars,
      new T.PointsMaterial({
        size: 1.5,
        vertexColors: true,
        sizeAttenuation: false,
        fog: false,
      }),
    ),
  );
  const gas = surface(1024, nebula);
  mesh(
    scene,
    new T.SphereGeometry(4200, 28, 16),
    new T.MeshBasicMaterial({
      map: gas,
      toneMapped: false,
      side: T.BackSide,
      fog: false,
      depthWrite: false,
    }),
  ).renderOrder = 3;
  // Planet mit Wolkendecke und leuchtender Atmosphäre.
  const clouds = surface(1024, (g, n) => {
    g.fillStyle = "#0a1c38";
    g.fillRect(0, 0, n, n);
    for (let i = 0; i < 23000; i++) {
      const x = rnd() * n,
        y = rnd() * n,
        r = 1 + rnd() ** 4 * 50;
      g.fillStyle = ["#91b6ce38", "#487f9f55", "#1f436c80", "#07153266"][i % 4];
      g.beginPath();
      g.ellipse(
        x,
        y,
        r,
        r * 0.33,
        Math.sin(x * 0.015 + y * 0.01) * 0.4,
        0,
        tau,
      );
      g.fill();
    }
  });
  const planet = mesh(
    scene,
    new T.SphereGeometry(1800, 56, 34),
    new T.ShaderMaterial({
      uniforms: {
        clouds: { value: clouds },
        drift: { value: 0 },
        relief: { value: false },
      },
      vertexShader:
        "varying vec2 st; varying vec3 N; varying vec3 eye;void main(){st=uv;N=normal;vec4 wp=modelMatrix*vec4(position,1.);eye=cameraPosition-wp.xyz;gl_Position=projectionMatrix*viewMatrix*wp;}",
      fragmentShader: `uniform sampler2D clouds; uniform float drift; uniform bool relief;varying vec2 st;varying vec3 N;varying vec3 eye;
 void main(){vec3 n=normalize(N);float edge=pow(1.-max(0.,dot(n,normalize(eye))),3.);
 float lit=clamp(dot(n,normalize(vec3(.65,.5,-.36)))*1.6,0.,1.);
 vec3 land=texture2D(clouds,st*vec2(6.,4.)).rgb*.74+texture2D(clouds,st*vec2(35.,18.)).rgb*.28;
 // Höhenversatz und versetzte Wolkenschatten am Tag-Nacht-Übergang.
 vec3 night=vec3(0.);
 if(relief){
 vec2 wind=st*vec2(8.,5.)+vec2(drift,0.)+n.xy*.08;
 float cloud=smoothstep(.11,.36,texture2D(clouds,wind).b);
 float shadow=smoothstep(.11,.36,texture2D(clouds,wind+vec2(.006,.004)).b);
 // Siedlungen auf der Nachtseite, unterhalb der Wolkendecke.
 vec2 district=floor(st*vec2(2400.,1200.));
 float lamp=fract(sin(dot(district,vec2(12.9898,78.233)))*43758.5453);
 float city=smoothstep(.14,.31,land.b)*smoothstep(.84,1.,lamp);
 float arc=abs(n.y+.032*sin(st.x*62.83+drift*8.));
 night=(1.-lit)*(1.-cloud*.8)*(vec3(1.,.58,.24)*city+
  vec3(.02,.36,.32)*(1.-smoothstep(.0,.06,abs(arc-.77)))*(.5+.5*sin(st.x*427.26)));
 land=mix(land*(1.-shadow*.38),mix(vec3(.97,.48,.28),vec3(.74,.90,1.),lit),cloud*.52);
 }
 vec3 c=night+mix(vec3(.016,.04,.09),land,lit*.86)+vec3(.08,.33,.65)*edge+vec3(.45,.42,.36)*pow(edge,4.);
 gl_FragColor=vec4(c,1.);}`,
    }),
    -180,
    -1840,
    -1420,
  );
  planet.renderOrder = 2;
  const sun = glow(scene, tex, 0xff853c, 1160, 485, 485, -2120);
  sun.material.fog = false;
  const halo = glow(scene, tex, 0xffc077, 300, 485, 485, -2110);
  halo.scale.x = 2050;
  halo.scale.y = 47;
  halo.material.fog = false;
  mesh(
    scene,
    new T.SphereGeometry(46, 16, 10),
    new T.MeshBasicMaterial({ color: 0xfff7d9, fog: false, toneMapped: false }),
    485,
    485,
    -2110,
  );
  // Kleine Reflexionskarte für Cockpit, Tragflächen und Träger.
  const env = document.createElement("canvas");
  env.width = 256;
  env.height = 128;
  const ctx = env.getContext("2d");
  ctx.drawImage(gas.image, 0, 0, 256, 128);
  const horizon = ctx.createLinearGradient(0, 56, 0, 116);
  horizon.addColorStop(0, "#66bfff00");
  horizon.addColorStop(0.16, "#98dbff");
  horizon.addColorStop(0.22, "#305178");
  horizon.addColorStop(1, "#0a1022");
  ctx.fillStyle = horizon;
  ctx.fillRect(0, 56, 256, 72);
  ctx.fillStyle = "#ffca8a";
  ctx.fillRect(68, 48, 7, 9);
  planet.userData.env = new T.CanvasTexture(env);
  planet.userData.env.mapping = T.EquirectangularReflectionMapping;
  planet.userData.env.encoding = T.sRGBEncoding;
  return planet;
}
// Kleine Segmente, Fenster und Leuchtringe auf eine gemeinsame Textur zeichnen.
function nozzle(cold) {
  const map = surface(128, (g, n) => {
    g.translate(n / 2, n / 2);
    const grad = g.createRadialGradient(0, 0, 0, 0, 0, 64);
    for (const [t, c] of [
      [0, cold ? "#ffffff" : "#332023"],
      [0.57, cold ? "#acf1ff" : "#1b151a"],
      [0.63, "#192637"],
      [0.72, "#485a68"],
      [0.79, cold ? "#68cffa" : "#ce5428"],
      [0.88, cold ? "#ccffff" : "#ff9950"],
      [0.91, "#263441"],
      [1, "#101827"],
    ])
      grad.addColorStop(t, c);
    g.fillStyle = grad;
    g.beginPath();
    g.arc(0, 0, 64, 0, tau);
    g.fill();
    g.fillStyle = "#111d2c";
    for (let i = 0; i < 12; i++) {
      g.fillRect(39, -3, 17, 6);
      g.rotate(tau / 12);
    }
  });
  return new T.MeshBasicMaterial({ map, alphaTest: 0.48 });
}
function carrier(world, tex, full) {
  const group = new T.Group(),
    rnd = random(641);
  const panels = surface(512, (g, n) => {
    g.fillStyle = "#141b29";
    g.fillRect(0, 0, n, n);
    for (let y = 0; y < n; y += 32) {
      for (let x = 0; x < n;) {
        const w = 16 * Math.ceil(rnd() * 6),
          l = 64 + Math.floor(rnd() * 55);
        g.fillStyle = "rgb(" + l + "," + (l + 9) + "," + (l + 20) + ")";
        g.fillRect(x + 1, y + 1, w - 2, 30);
        g.fillStyle = "#bfdaea57";
        g.fillRect(x + 2, y + 1, w - 4, 2);
        g.fillStyle = "#151d2e";
        if (rnd() > 0.42) g.fillRect(x + 4, y + 6, w * 0.4, 6);
        if (rnd() > 0.63) {
          g.fillStyle = "#e0aa69";
          g.fillRect(x + 6, y + 22, 7, 3);
        }
        x += w;
      }
    }
  });
  panels.repeat.set(3, 1);
  panels.anisotropy = full ? 4 : 1;
  const faces = full ? [] : [nozzle(false), nozzle(true)];
  const skin = !full
      ? new T.MeshLambertMaterial({ map: panels })
      : new T.MeshStandardMaterial({
          map: panels,
          bumpMap: panels,
          bumpScale: 0.22,
          metalness: 0.62,
          roughness: 0.42,
        }),
    iron = mat(0x101927),
    edge = mat(0x354052),
    orange = mat(0xb94b21),
    light = hot(0xffad55),
    blue = hot(0x7cdeff);
  // Ein zusammenhängender Lichtstreifen ersetzt viele kleine Fenster und Stege.
  const band = full
    ? null
    : new T.MeshBasicMaterial({
        map: surface(256, (g, n) => {
          g.fillStyle = "#081422";
          g.fillRect(0, 0, n, n);
          for (let i = 0; i < 8; i++) {
            const x = i * 32;
            g.fillStyle = "#26384c";
            g.fillRect(x, 0, 29, n);
            g.fillStyle = "#101a28";
            g.fillRect(x + 1, 15, 27, 44);
            g.fillRect(x + 1, 190, 27, 48);
            g.fillStyle = i % 3 ? "#fec075" : "#6ce4ff";
            g.fillRect(x + 3, 109, 22, 8);
            for (let j = 0; j < 4; j++) g.fillRect(x + 3 + j * 6, 199, 3, 9);
            g.fillStyle = "#465366";
            g.fillRect(x + 2, 127, 25, 38);
          }
        }),
      });
  for (const b of world.boxes) {
    const { x, y, z, w, h, d } = b;
    box(group, skin, x, y, z, w, h, d);
    for (const side of [-1, 1]) {
      const u = x + side * w * 0.5;
      box(group, iron, u, y, z, 1.2, h * 0.28, d);
      if (!full) {
        const plate = new T.PlaneGeometry(d, h * 0.5);
        const uv = plate.attributes.uv;
        for (let i = 0; i < uv.count; i++) uv.setX(i, (uv.getX(i) * d) / 78);
        mesh(group, plate, band, u + side * 0.64, y, z).rotation.y =
          (side * Math.PI) / 2;
      }
      for (let k = 0; k < d - 10; k += full ? 12 : 32) {
        const t = z - d / 2 + k + 5;
        box(group, skin, u + side * 0.68, y - h * 0.062, t, 0.25, h * 0.11, 10);
        box(
          group,
          k % 5 ? edge : orange,
          u + side * 0.84,
          y,
          t + 5,
          0.45,
          h * 0.57,
          0.55,
        );
        box(group, iron, u, y - h * 0.32, t, 1.4, 1.8, 9);
        if (full)
          for (let l = 0; l < 5; l++)
            if (rnd() > 0.28)
              box(
                group,
                k % 5 ? light : blue,
                u + side * 0.72,
                y - h * 0.32,
                t - 3 + l * 1.4,
                0.12,
                0.36,
                0.82,
              );
      }
      box(group, edge, u, y + h * 0.17, z, 1.4, 0.6, d);
      if (full)
        for (let j = 0; j < d - 4; j += 7) {
          const depth = z - d * 0.5 + j;
          box(
            group,
            j % 3 ? light : blue,
            u + side * 0.68,
            y + 0.4,
            depth,
            0.2,
            0.38,
            4,
          );
          box(
            group,
            iron,
            u,
            y + h * 0.33,
            depth,
            1 + rnd(),
            h * 0.22,
            1 + rnd() * 3,
          );
        }
      const face = z + side * (d * 0.5 + 0.3);
      box(group, iron, x, y, face, w * 0.94, h * 0.82, 0.8);
      for (let j = 0; j < 4; j++) {
        const px = x + w * (j - 1.5) * 0.217,
          r = Math.min(w * 0.083, h * 0.25);
        if (!full) {
          mesh(
            group,
            new T.PlaneGeometry(2 * r, 2 * r),
            faces[side > 0 ? 1 : 0],
            px,
            y,
            face + side * 0.45,
          ).rotation.y = side > 0 ? 0 : Math.PI;
          continue;
        }
        mesh(
          group,
          new T.CylinderGeometry(r, r * 1.16, 1.7, 12),
          edge,
          px,
          y,
          face,
        ).rotation.x = Math.PI / 2;
        mesh(
          group,
          new T.TorusGeometry(r * 0.85, r * 0.09, 4, 16),
          side > 0 ? blue : orange,
          px,
          y,
          face + side * 1.05,
        );
        mesh(
          group,
          new T.CircleGeometry(r * 0.62, 32),
          side > 0 ? blue : iron,
          px,
          y,
          face + side * 1.18,
        ).rotation.y = side > 0 ? 0 : Math.PI;
        if (side > 0) {
          for (let k = 0; k < 12; k++) {
            const t = (k * tau) / 12;
            box(
              group,
              iron,
              px + Math.cos(t) * r * 0.73,
              y + Math.sin(t) * r * 0.73,
              face + 1.24,
              r * 0.28,
              r * 0.09,
              0.32,
            ).rotation.z = t;
          }
          if (h > 20 && w > 30) {
            const plume = glow(group, tex, 0x42beff, r * 5, px, y, face + 2);
            plume.material.opacity = 0.7;
          }
        }
      }
      for (let i = 0; i < (full ? 12 : 4); i++) {
        const h1 = rnd() * 2 + 0.5;
        box(
          group,
          i % 5 ? edge : orange,
          x + (rnd() - 0.5) * w * 0.86,
          y + side * h * 0.5,
          z + (rnd() - 0.5) * d * 0.88,
          w * 0.1,
          h1,
          3 + rnd() * 6,
        );
      }
    }
  }
  compact(group);
  return group;
}
function fighter() {
  const g = new T.Group(),
    hull = mat(0x852e33),
    dark = mat(0x2d303c),
    flare = hot(0xff4d25);
  mesh(g, new T.OctahedronGeometry(1.22), dark).scale.set(1, 0.66, 1.8);
  for (const d of [-1, 1]) {
    box(g, hull, d * 1.45, 0, 0.55, 2.65, 0.24, 1.55).rotation.z = d * 0.36;
    box(g, dark, d * 2.3, 0.1, 0, 0.45, 1.55, 2.9).rotation.x = 0.3;
    box(g, flare, d * 2.3, 0, -1.42, 0.28, 0.31, 0.12);
    box(g, flare, d * 2.3, 0.1, 1.42, 0.45, 0.8, 0.13);
  }
  compact(g);
  return g;
}
function objectPool(n, fn) {
  return Array.from({ length: n }, (_, i) => fn(i));
}
export class SpaceView {
  constructor(renderer) {
    this.renderer = renderer;
    this.scene = new T.Scene();
    this.scene.fog = new T.FogExp2(0x193057, 0.0018);
    this.camera = new T.PerspectiveCamera(65, 1, 0.15, 5000);
    const root = this.scene,
      tex = (this.tex = glowTexture());
    this.planet = sky(root, tex);
    root.add(new T.HemisphereLight(0xc3d9ff, 0x424468, 0.46));
    const sun = new T.DirectionalLight(0xffc690, 1.55);
    sun.position.set(5, 7, -6);
    root.add(sun);
    const rim = new T.DirectionalLight(0x74baff, 0.42);
    rim.position.set(-5, 1, 4);
    root.add(rim);
    this.ships = [ship(0x5afff5, tex), ship(0xff9649, tex)];
    this.foes = objectPool(6, fighter);
    this.hulls = [];
    root.add(...this.ships, ...this.foes);
    const grain = surface(512, (g, n) => {
      const r = random(947);
      g.fillStyle = "#554940";
      g.fillRect(0, 0, n, n);
      for (let i = 0; i < 27000; i++) {
        const size = 1 + 28 * r() ** 7,
          x = r() * n,
          y = r() * n;
        g.fillStyle = i % 3 ? "#100d1838" : "#e8d1ba47";
        g.fillRect(x, y, size, 0.6 * size);
      }
    });
    grain.repeat.set(4, 2);
    const stone = new T.MeshPhongMaterial({
        map: grain,
        bumpMap: grain,
        bumpScale: 0.16,
        shininess: 5,
        specular: 0x282329,
      }),
      rnd = random(73);
    this.frustum = new T.Frustum();
    this.clip = new T.Matrix4();
    this.bounds = new T.Sphere();
    const plain = new T.MeshLambertMaterial({ map: grain });
    this.rocks = objectPool(3, (i) => {
      const geo = new T.IcosahedronGeometry(1, [0, 2, 4][i]),
        a = geo.attributes.position;
      for (let j = 0; j < a.count; j++) {
        const x = a.getX(j),
          y = a.getY(j),
          z = a.getZ(j),
          r =
            1 +
            0.12 * Math.sin(x * 5 + z * 3 + y * 4) +
            0.055 * Math.sin(x * 17 - y * 11 + z * 9) +
            0.029 * Math.sin(z * 39 - y * 47);
        a.setXYZ(j, x * r, y * r, z * r);
      }
      geo.computeVertexNormals();
      const m = new T.InstancedMesh(geo, i === 2 ? stone : plain, 128);
      m.frustumCulled = false;
      root.add(m);
      return m;
    });
    this.targets = objectPool(4, () => {
      const g = new T.Group();
      mesh(g, new T.SphereGeometry(4, 20, 12), hot(0xffac47));
      for (let j = 0; j < 3; j++)
        mesh(
          g,
          new T.TorusGeometry(5.2, 0.45, 6, 32),
          hot(j === 0 ? 0xff5021 : 0x84331c),
        ).rotation.y = j * 1.04;
      glow(g, tex, 0xff6924, 33, 0, 0, 0);
      root.add(g);
      return g;
    });
    // Leuchtring mit schmaler Innenkante, segmentiertem Lauflicht und Lichtsaum.
    // Alle sechs Tore teilen sich Geometrie und Material.
    const rimGeometry = new T.RingGeometry(4, 6, 96);
    this.gateLight = new T.ShaderMaterial({
      transparent: true,
      side: T.DoubleSide,
      depthWrite: false,
      blending: T.AdditiveBlending,
      uniforms: { phase: { value: 0 } },
      vertexShader: `
        varying vec2 local;
        void main(){
          local=position.xy;
          gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);
        }`,
      fragmentShader: `
        varying vec2 local;
        uniform float phase;
        void main(){
          float d=length(local)-5.;
          float a=atan(local.y,local.x);
          float pulse=.7+.3*cos(3.*a-phase);
          float band=1.-smoothstep(.07,.145,abs(d));
          float rim=1.-smoothstep(.022,.072,abs(d+.23));
          float notch=smoothstep(.08,.22,abs(sin(12.*a)));
          float glow=pow(max(0.,1.-abs(d)),3.)*pulse;
          vec3 color=vec3(.02,.64,.94)*glow*.78+
            vec3(.36,1.,.93)*band*(.36+.64*notch)+
            vec3(.74,1.,.94)*rim*pulse;
          gl_FragColor=vec4(color,1.);
        }`,
    });
    this.gates = field(0).gates.map((p) =>
      mesh(root, rimGeometry, this.gateLight, p.x, p.y, p.z),
    );
    const bolt = new T.CylinderGeometry(0.094, 0.094, 6, 5);
    bolt.rotateX(Math.PI / 2);
    // Ein Zeichenaufruf für alle Projektile, auch bei Kreuzfeuer.
    this.bolts = new T.InstancedMesh(bolt, hot(0xffffff), 36);
    this.bolts.frustumCulled = false;
    this.bolts.instanceMatrix.setUsage(T.DynamicDrawUsage);
    this.boltPose = new T.Object3D();
    this.boltAim = new T.Vector3();
    this.plasma = [0x72ffff, 0xffb34c, 0xff431e, 0xff72fa].map(
      (color) => new T.Color(color),
    );
    root.add(this.bolts);
    this.fire = surface(256, fireball);
    this.bursts = objectPool(16, () => glow(root, tex, 0xff8e31, 6, 0, 0, 0));
    const spark = new T.BufferGeometry();
    this.sparks = new Float32Array(16 * 18 * 6);
    spark.setAttribute("position", new T.BufferAttribute(this.sparks, 3));
    this.spray = new T.LineSegments(
      spark,
      new T.LineBasicMaterial({
        color: 0xffb860,
        blending: T.AdditiveBlending,
        transparent: true,
      }),
    );
    this.spray.frustumCulled = false;
    root.add(this.spray);
    this.overlay = document.createElement("canvas");
    this.overlay.className = "orbitHUD";
    this.overlay.style.pointerEvents = "none";
    renderer.domElement.after(this.overlay);
    this.ctx = this.overlay.getContext("2d");
    this.dust = new T.BufferGeometry();
    const pts = new Float32Array(420 * 6);
    for (let i = 0; i < pts.length; i += 6) {
      pts[i] = rnd() * 110;
      pts[i + 1] = rnd() * 110;
      pts[i + 2] = rnd() * 110;
    }
    this.dust.setAttribute("position", new T.BufferAttribute(pts, 3));
    const lines = new T.LineSegments(
      this.dust,
      new T.LineBasicMaterial({
        color: 0xc6e8ff,
        transparent: true,
        opacity: 0.5,
      }),
    );
    lines.frustumCulled = false;
    root.add(lines);
    this.flash = new T.PointLight(0xff7724, 0, 52, 1.6);
    this.drive = new T.PointLight(0x68ddff, 1, 15, 2);
    root.add(this.flash, this.drive);
    this.waves = objectPool(8, () =>
      mesh(
        root,
        new T.RingGeometry(0.91, 1, 64),
        new T.MeshBasicMaterial({
          transparent: true,
          depthWrite: false,
          blending: T.AdditiveBlending,
          side: T.DoubleSide,
        }),
      ),
    );
    this.trails = objectPool(4, () => {
      const g = new T.BufferGeometry(),
        faces = [];
      for (let j = 0; j < 24; j++) {
        const a = 2 * j;
        faces.push(a, a + 1, a + 2, a + 2, a + 1, a + 3);
      }
      g.setIndex(faces);
      g.setAttribute("color", new T.BufferAttribute(new Float32Array(150), 3));
      g.setAttribute(
        "position",
        new T.BufferAttribute(new Float32Array(150), 3),
      );
      const o = mesh(
        root,
        g,
        new T.MeshBasicMaterial({
          vertexColors: true,
          transparent: true,
          side: T.DoubleSide,
          depthWrite: false,
          blending: T.AdditiveBlending,
        }),
      );
      o.frustumCulled = false;
      o.history = [];
      return o;
    });
  }
  update(s, me, dt, reduced) {
    const a = s.space,
      p = s.players[me],
      cam = this.camera,
      w = innerWidth,
      h = innerHeight;
    // In Three r128 vor compile() vorfiltern, damit kein verschachtelter
    // Renderdurchlauf den aktuellen Lichtzustand der Szene zurücksetzt.
    if (this.full && !this.reflection) {
      const generator = new T.PMREMGenerator(this.renderer);
      const source = this.planet.userData.env;
      this.reflection = generator.fromEquirectangular(source);
      source.dispose();
      generator.dispose();
    }
    this.scene.environment = this.full ? this.reflection.texture : null;
    this.planet.material.uniforms.relief.value = !this.low;
    if (!reduced && !this.low)
      this.planet.material.uniforms.drift.value += Math.min(dt, 0.05) * 0.002;
    const world = field(s.level);
    if (this.level !== s.level) {
      this.level = s.level;
      this.scene.fog.color.set([0x193057, 0x69343c, 0x38215e][s.level]);
      this.scene.fog.density = [0.0018, 0.003, 0.0026][s.level];
      const tmp = new T.Object3D();
      this.transforms = world.rocks.map((r, j) => {
        tmp.position.copy(r);
        tmp.rotation.set(j, 2 * j, 0.5 * j);
        tmp.scale.setScalar(r.r);
        tmp.updateMatrix();
        return tmp.matrix.clone();
      });
    }
    const detail = this.full ? 1 : 0;
    if (!this.hulls[detail]) {
      this.hulls[detail] = carrier(field(0), this.tex, this.full);
      this.scene.add(this.hulls[detail]);
    }
    for (const hull of this.hulls)
      if (hull) hull.visible = hull === this.hulls[detail];
    if (this.warmed !== detail) {
      this.renderer.compile(this.scene, cam);
      this.warmed = detail;
    }
    const clock = s.t;
    this.drive.position.copy(p).addScaledVector(p.f, -3);
    this.drive.color.setHex(me ? 0xff7632 : 0x31adff);
    this.drive.intensity = this.low ? 0 : p.dash ? 1.15 : 0.21;
    this.flash.intensity = 0;
    this.waves.forEach((o, i) => {
      const e = a.fx[a.fx.length - 1 - i];
      o.visible = false;
      if (!e || e.kind === "spark" || reduced) return;
      const age = clock - e.t,
        big = e.kind === "core",
        u = age / (big ? 1.16 : 0.57);
      if (u < 0 || u > 1) return;
      o.visible = true;
      o.position.copy(e);
      o.quaternion.copy(cam.quaternion);
      o.rotateX(1.19);
      o.rotateY(0.22);
      const r = (big ? 48 : e.kind === "kill" ? 16 : 6) * Math.sqrt(u);
      o.scale.setScalar(r);
      o.material.opacity = (1 - u) ** 2 * 0.88;
      o.material.color.setHex(
        e.kind === "gate"
          ? 0x52ffff
          : e.kind === "impact"
            ? 0x63aaff
            : 0xffb956,
      );
      if (!this.low && this.flash.intensity === 0) {
        this.flash.position.copy(e);
        this.flash.color.copy(o.material.color);
        this.flash.intensity = (1 - u) ** 4 * (big ? 12 : 6);
      }
    });
    this.trails.forEach((o, i) => {
      if (this.low && !s.players[i >> 1].dash) {
        o.visible = false;
        o.history.length = 0;
        return;
      }
      const ship = s.players[i >> 1],
        side = right(ship),
        h = o.history;
      const pos = v(ship)
        .addScaledVector(side, i % 2 ? 0.63 : -0.63)
        .addScaledVector(ship.up, -0.1)
        .addScaledVector(ship.f, -1.5);
      if (
        this.run !== s.runId ||
        h[0]?.pos.distanceTo(pos) > 16 ||
        !ship.hp ||
        reduced
      )
        h.length = 0;
      if (!h.length || s.t > h[0].t + 0.011) h.unshift({ pos, t: s.t, side });
      if (h.length > 25) h.pop();
      const attr = o.geometry.attributes.position;
      const duration = ship.dash ? 0.5 : 0.33;
      const color = o.geometry.attributes.color;
      let j = 0;
      for (const sample of h) {
        const age = s.t - sample.t;
        if (age > duration) break;
        const fade = Math.max(0, 1 - Math.max(age / duration, j / 24));
        const w = (ship.dash ? 0.17 : 0.082) * fade;
        const intensity = fade ** 3;
        for (let k = 2 * j; k <= 2 * j + 1; k++)
          color.setXYZ(
            k,
            intensity * (i < 2 ? 0.1 : 1),
            intensity * (i < 2 ? 0.75 : 0.32),
            intensity * (i < 2 ? 1 : 0.04),
          );
        const a = sample.pos,
          u = sample.side;
        attr.setXYZ(2 * j, a.x - u.x * w, a.y - u.y * w, a.z - u.z * w);
        attr.setXYZ(2 * j + 1, a.x + u.x * w, a.y + u.y * w, a.z + u.z * w);
        j++;
      }
      color.needsUpdate = true;
      attr.needsUpdate = true;
      o.geometry.setDrawRange(0, Math.max(0, j - 1) * 6);
      o.visible = !reduced && ship.hp > 0 && j > 1;
    });
    const boost = p.dash > 0 || s.overdrive > 0;
    for (const [i, o] of this.ships.entries()) {
      const q = s.players[i];
      o.visible = q.hp > 0 || !s.duel;
      o.position.copy(q);
      o.up.copy(q.up);
      o.lookAt(v(q).sub(q.f));
      o.rotateZ(-q.steer * 0.54);
      o.rotateX(q.pitch * 0.13);
      const burn = reduced ? 1 : 1 + .08*Math.sin(s.t*24+i) + .04*Math.cos(s.t*39);
      for (const part of o.children) {
        if (part.name === "guard") part.visible = q.inv > 0;
        if (part.name === "flame")
          part.scale.y = burn * (q.dash || s.overdrive > 0 ? 3 : 0.9 + q.speed / 65);
        if (part.name === "engineGlow")
          part.scale.setScalar(burn * (q.dash || s.overdrive > 0 ? 3.5 : 1.6));
        if (part.name === "engineGlow" || part.name === "flame")
          part.visible = q.hp > 0;
      }
    }
    this.foes.forEach((o, i) => {
      const e = a.foes[i];
      o.visible = !!e?.hp;
      if (o.visible) {
        o.position.copy(e);
        o.lookAt(v(e).sub(e.f));
        o.rotateZ(0.38 * Math.sin(s.t * 2 + i));
      }
    });
    this.targets.forEach((o, i) => {
      o.visible = !!a.cores[i];
      if (o.visible) {
        o.position.copy(world.cores[i]);
        o.rotation.set(s.t * 0.41, s.t * 1.7, i);
      }
    });
    this.gateLight.uniforms.phase.value = reduced ? 0 : clock * 3;
    this.gates.forEach(
      (o, i) => (o.visible = !s.duel && !s.collected.includes(i)),
    );
    const shots = this.bolts;
    shots.count = Math.min(a.bolts.length, shots.instanceMatrix.count);
    shots.visible = shots.count > 0;
    for (let i = 0; i < shots.count; i++) {
      const b = a.bolts[i],
        o = this.boltPose;
      o.position.copy(b);
      o.lookAt(this.boltAim.copy(b).add(b.v));
      o.scale.x = o.scale.y = b.pulse ? 4 : 1;
      o.scale.z = b.team === 2 ? 0.68 : 1;
      o.updateMatrix();
      shots.setMatrixAt(i, o.matrix);
      shots.setColorAt(i, this.plasma[b.pulse ? 3 : b.team]);
    }
    if (shots.visible) {
      shots.instanceMatrix.needsUpdate = true;
      shots.instanceColor.needsUpdate = true;
    }
    let count = 0;
    this.bursts.forEach((o, i) => {
      const f = a.fx[i];
      o.visible = !!f;
      if (!f) return;
      const u = Math.max(0, clock - f.t) / (f.kind === "core" ? 1.3 : 0.69);
      const r = f.kind === "core" ? 42 : f.kind === "kill" ? 14 : 5;
      o.position.copy(f);
      o.scale.setScalar(r * (0.42 + u) * 1.7);
      o.material.opacity = Math.max(0, 1 - u) * (reduced ? 0.32 : 1);
      const fire = !this.low && (f.kind === "core" || f.kind === "kill");
      o.material.map = fire ? this.fire : this.tex;
      o.material.rotation = fire && !reduced ? u * 0.45 + i : 0;
      o.material.color.setHex(
        fire ? 0xffffff : f.kind === "gate" ? 0x36ffff : 0xff8225,
      );
      if (u >= 1 || reduced) return;
      for (let j = 0; j < 18; j++) {
        const amp = r * Math.sqrt(u) * (0.54 + 0.4 * Math.sin(j * 45));
        for (const m of [1, 0.75 + u * 0.25]) {
          this.sparks[count++] = f.x + Math.cos(j * 7) * amp * m;
          this.sparks[count++] = f.y + Math.sin(j * 7) * amp * m;
          this.sparks[count++] = f.z + Math.sin(j * 9) * amp * m;
        }
      }
    });
    this.spray.geometry.attributes.position.needsUpdate = true;
    this.spray.geometry.setDrawRange(0, count / 3);
    const dr = this.dust.attributes.position.array;
    const limit = this.low ? 900 : dr.length;
    this.dust.setDrawRange(0, limit / 3);
    for (let i = 0; i < limit; i += 6)
      for (let j = 0; j < 3; j++) {
        const k = ["x", "y", "z"][j];
        dr[i + j] = ((dr[i + j] - p[k] + 5555) % 110) - 55 + p[k];
        dr[i + j + 3] =
          dr[i + j] + p.vel[k] * (reduced ? 0 : boost ? 0.065 : 0.018);
      }
    this.dust.attributes.position.needsUpdate = true;
    const up = v(p.up),
      forward = v(p.f);
    const back = w < h ? 12 : 8.7;
    const pos = v(p).addScaledVector(forward, -back).addScaledVector(up, 2.55);
    if (!reduced) {
      // Leichte seitliche Kamerafahrt beim Einlenken, Blick bleibt auf dem Ziel.
      pos.addScaledVector(right(p), -p.steer * (w < h ? 0.46 : 0.82));
      pos.addScaledVector(up, 0.28 * Math.abs(p.steer));
    }
    const neueSicht = !this.lastGoal || this.run !== s.runId || reduced || cam.position.distanceTo(pos)>24;
    if (neueSicht)
      cam.position.copy(pos);
    else followCamera(cam.position, this.lastGoal, pos, dt);
    this.lastGoal = pos;
    this.run = s.runId;
    if (obstruction(cam.position, s.level, 0))
      cam.position.copy(p).addScaledVector(forward, -4).addScaledVector(up, 1);
    cam.up.copy(up);
    cam.aspect = w / h;
    const zielFov =
      (w < h ? 76 : 62) +
      (reduced ? 0 : Math.min(13, Math.max(0, p.speed - 32) * 0.24));
    const nachlauf = neueSicht ? 1 : 1-Math.exp(-12*dt);
    cam.fov += (zielFov-cam.fov)*nachlauf;
    this.neigung = (this.neigung || 0)*(1-nachlauf) + (reduced ? 0 : -p.steer*.16)*nachlauf;
    cam.updateProjectionMatrix();
    cam.lookAt(v(p).addScaledVector(forward, 45));
    cam.rotateZ(this.neigung);
    if (!reduced) {
      const impact = a.fx.find(
        (e) =>
          e.kind === "impact" && clock - e.t < 0.32 && len(diff(e, p)) < 14,
      );
      if (impact)
        cam.rotateX(
          0.021 *
            Math.sin((clock - impact.t) * 55) *
            (1 - (clock - impact.t) / 0.32),
        );
    }
    // Das Kollisionsfeld bleibt identisch. Die projizierte Größe bestimmt nur das Modell.
    cam.updateMatrixWorld();
    this.frustum.setFromProjectionMatrix(
      this.clip.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse),
    );
    for (const mesh of this.rocks) mesh.count = 0;
    const projection = h * cam.projectionMatrix.elements[5] * 0.5;
    for (const [j, rock] of world.rocks.entries()) {
      this.bounds.center.copy(rock);
      this.bounds.radius = rock.r * 1.22;
      if (!this.frustum.intersectsSphere(this.bounds)) continue;
      const pixels =
        (projection * rock.r) /
        Math.max(1, cam.position.distanceTo(this.bounds.center));
      const tier =
        pixels < (this.full ? 4 : 12)
          ? 0
          : pixels > (this.full ? 18 : 36) && !this.low
            ? 2
            : 1;
      const m = this.rocks[tier];
      m.setMatrixAt(m.count++, this.transforms[j]);
    }
    for (const m of this.rocks) {
      m.visible = m.count > 0;
      if (m.visible) m.instanceMatrix.needsUpdate = true;
    }
    this.renderer.render(this.scene, cam);
    this.hud(s, me, w, h, reduced);
  }
  hud(s, me, w, h, reduced) {
    const c = this.ctx,
      p = s.players[me],
      a = s.space;
    if (this.overlay.width !== w || this.overlay.height !== h) {
      this.overlay.width = w;
      this.overlay.height = h;
    }
    c.clearRect(0, 0, w, h);
    // Beweglicher Fluglageanzeiger mit freier Sicht auf den Zielpunkt
    if (p.hp > 0) {
      c.save();
      c.translate(w/2,h/2);
      if (!reduced) c.rotate(-p.steer*.22);
      const radius = Math.min(w,h)*.144;
      c.strokeStyle = p.dash || s.overdrive > 0 ? "#ffcf78" : "#9afaff";
      c.globalAlpha=.7;
      c.lineWidth=Math.max(1,radius*.019);
      c.beginPath();
      for (let side=0;side<2;side++){
        c.moveTo(radius,-radius*.11); c.lineTo(radius,0); c.lineTo(radius*1.42,0);
        for(let j=-3;j<=3;j++) if(j){
          const y=radius*.115*j;
          c.moveTo(radius*1.19,y); c.lineTo(radius*(j%2?1.26:1.34),y);
        }
        c.scale(-1,1);
      }
      c.stroke(); c.restore();
    }
    const hit = a.fx.find(
      (e) => e.kind === "impact" && s.t - e.t < 0.45 && len(diff(e, p)) < 20,
    );
    if (hit && !reduced) {
      const shade = c.createRadialGradient(
        w / 2,
        h / 2,
        h * 0.15,
        w / 2,
        h / 2,
        Math.hypot(w, h) * 0.5,
      );
      shade.addColorStop(0, "#ff421300");
      shade.addColorStop(1, "#ff4213cc");
      c.save();
      c.globalAlpha = Math.max(0, 1 - (s.t - hit.t) / 0.45);
      c.fillStyle = shade;
      c.fillRect(0, 0, w, h);
      c.restore();
    }
    const cam = this.camera;
    const lock = target(s, p);
    const aim = v(p).addScaledVector(p.f, 45).project(cam);
    const x = ((aim.x + 1) * w) / 2,
      y = ((1 - aim.y) * h) / 2;
    c.lineWidth = 1.6;
    c.strokeStyle = lock ? "#7bffcf" : "#d9f7ffbf";
    c.fillStyle = c.strokeStyle;
    c.beginPath();
    c.arc(x, y, 1.7, 0, tau);
    c.fill();
    for (let i = 0; i < 4; i++) {
      c.beginPath();
      c.arc(x, y, 14, (i * Math.PI) / 2 + 0.28, ((i + 1) * Math.PI) / 2 - 0.28);
      c.stroke();
    }
    function marker(q, title, color, guide) {
      const z = v(q).project(cam),
        d = len(diff(q, p));
      if (d < 2) return;
      let X = ((z.x + 1) * w) / 2,
        Y = ((1 - z.y) * h) / 2;
      const off =
        z.z > 1 || X < 22 || X > w - 22 || Y < h * 0.16 || Y > h * 0.78;
      if (off) {
        if (!guide) return;
        const theta = Math.atan2(
          (Y - y) * (z.z > 1 ? -1 : 1),
          (X - x) * (z.z > 1 ? -1 : 1),
        );
        X = x + Math.cos(theta) * w * 0.36;
        Y = y + Math.sin(theta) * h * 0.25;
        c.save();
        c.translate(X, Y);
        c.rotate(theta);
        c.fillStyle = color;
        c.beginPath();
        c.moveTo(9, 0);
        c.lineTo(-6, -6);
        c.lineTo(-3, 0);
        c.lineTo(-6, 6);
        c.fill();
        c.restore();
      } else {
        const r = Math.min(57, Math.max(10, (h * 1.85) / d));
        c.strokeStyle = color;
        c.lineWidth = 1.6;
        for (let i = 0; i < 4; i++) {
          c.save();
          c.translate(X, Y);
          c.rotate((i * Math.PI) / 2);
          c.beginPath();
          c.moveTo(-r, -r * 0.48);
          c.lineTo(-r, -r);
          c.lineTo(-r * 0.48, -r);
          c.stroke();
          c.restore();
        }
        Y -= r + 18;
      }
      if (title) {
        c.textAlign = "center";
        c.font = "bold 11px system-ui";
        c.fillStyle = color;
        c.shadowColor = "#000";
        c.shadowBlur = 5;
        c.fillText(
          title + "  " + Math.round(d) + " m",
          Math.min(w - 62, Math.max(62, X)),
          Y + 14,
        );
        c.shadowBlur = 0;
      }
    }
    const mate = s.players[1 - me];
    marker(
      mate,
      s.duel ? "P" + (2 - me) : mate.hp ? "P" + (2 - me) : "SOS",
      s.duel ? (lock ? "#ffda74" : "#ff6750") : mate.hp ? "#81fff6" : "#ff9a6e",
      true,
    );
    let nearest = Infinity,
      index = -1;
    field(s.level).cores.forEach((o, i) => {
      const d = len(diff(o, p));
      if (a.cores[i] && d < nearest) {
        index = i;
        nearest = d;
      }
    });
    if (index >= 0)
      marker(
        field(s.level).cores[index],
        "KERN " + a.cores[index],
        "#ffcd69",
        true,
      );
    for (const e of a.foes)
      if (e.hp && len(diff(e, p)) < 200)
        marker(e, "", lock?.pos === e ? "#92ffb8" : "#ff694d", false);
  }
}
