import {einrichten,parkett} from "./wohnung.mjs?v=790fda56c764";
import {sammelstueck} from "./sammlung.mjs?v=23";
import {innenwand,horizont} from "./atmosphaere.mjs?v=23";
import {stock as stockdaten} from "./stockwerke.mjs?v=23";
import {umfeld} from "./umfeld.mjs?v=23";
import {einzelstueck} from "./werkstatt.mjs?v=20";
import {ebene} from "./hotel.mjs?v=20";
import {inventar,hotelwand,hoteldekor} from "./hotelbau.mjs?v=20";
import {modell as ausstellungsstueck,auslagen} from "./schaufenster.mjs?v=20";
import {lauf,stufe as treppenstand,hoehe as geschosshoehe,gleich} from "./etagen.mjs?v=14";
import {fundstueck} from "./fundstuecke.mjs?v=13";
import {reise,architektur,kostuem} from "./viertel.mjs?v=13";
import {requisit} from "./requisiten.mjs?v=20";
import {kulisse,panorama,nacht} from "./kulisse.mjs?v=23";
import { bezirke, schild, kueste } from "./werft.mjs?v=8";
import { garderobe, vorschau } from "./masken.mjs?v=23";
import { pflaster } from "./landschaft.mjs?v=23";
import { effekte as baueEffekte } from "./effekte.mjs?v=14";
import { dinge, hafen, farben, welten, garten, karte, randfeld } from "./runde.mjs?v=66abb993b8ec";
const mobil = matchMedia("(pointer: coarse)").matches;
const T = THREE,
  pi = Math.PI,
  gruppe = () => new T.Group(),
  holz = 0xa65332,
  weiss = 0xfff6df,
  dunkel = 0x28213c,
  gold = 0xffba25,
  gruen = 0x2dae71,
  rot = 0xfa4840;
// Abgerundete Kanten spiegeln das Seitenlicht auch bei kleinen Figuren.
function baustein() {
  const geo = new T.BoxGeometry(1, 1, 1, 3, 3, 3);
  const { position, normal } = geo.attributes;
  const v = new T.Vector3(), kern = new T.Vector3();
  const kante = x => Math.abs(x) < .4 ? Math.sign(x)*.43 : x;
  for (let i=0; i<position.count; i++) {
    v.set(kante(position.getX(i)), kante(position.getY(i)), kante(position.getZ(i)));
    kern.copy(v).clampScalar(-.43, .43);
    v.sub(kern).normalize();
    normal.setXYZ(i, v.x, v.y, v.z);
    kern.addScaledVector(v,.07);
    position.setXYZ(i, kern.x, kern.y, kern.z);
  }
  return geo;
}
function sonnenschirm() {
  const geo = new T.CylinderGeometry(.06, .5, 1, 12, 1, true).toNonIndexed();
  const farben = [];
  for (let i = 0; i < geo.attributes.position.count; i++)
    farben.push(...(Math.floor(i/6)%2 ? [1,.92,.69] : [1,.42,.08]));
  geo.setAttribute("color", new T.Float32BufferAttribute(farben, 3));
  return geo;
}
const lack = (color = 0xffffff) => new T.MeshPhongMaterial({ color, specular: 0x241e2b, shininess: 21 });
const formen = [
    baustein(),
    new T.CylinderGeometry(0.5, 0.5, 1, mobil?12:16),
    new T.SphereGeometry(0.5, mobil?10:14, mobil?7:10),
    new T.ConeGeometry(0.5, 1, 10),
    new T.TorusGeometry(0.37, 0.13, mobil?6:8, mobil?16:24),
    sonnenschirm(),
  ],
  mats = new Map();
function teil(g, typ, c, x, y, z, w, h, d, rz = 0, rx = 0) {
  const key = typ === 5 ? "schirm" : c;
  if (!mats.has(key)) {
    const material = lack(c);
    material.vertexColors = !!formen[typ].attributes.color;
    mats.set(key, material);
  }
  const o = new T.Mesh(formen[typ], mats.get(key));
  o.castShadow = o.receiveShadow = true;
  o.position.set(x, y, z);
  o.scale.set(w, h, d);
  o.rotation.set(rx, 0, rz);
  g.add(o);
  return o;
}
const box = (g, ...a) => teil(g, 0, ...a),
  rund = (g, ...a) => teil(g, 1, ...a),
  ball = (g, ...a) => teil(g, 2, ...a),
  kegel = (g, ...a) => teil(g, 3, ...a),
  ring = (g, ...a) => teil(g, 4, ...a);
const schatten = document.createElement("canvas");
schatten.width = schatten.height = 64;
const ctx = schatten.getContext("2d"),
  verlauf = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
verlauf.addColorStop(0, "#21142399");
verlauf.addColorStop(0.57, "#27112655");
verlauf.addColorStop(1, "#25112d00");
ctx.fillStyle = verlauf;
ctx.fillRect(0, 0, 64, 64);
const weich = new T.MeshBasicMaterial({
    map: new T.CanvasTexture(schatten),
    transparent: true,
    depthWrite: false,
  }),
  boden = new T.PlaneGeometry();
function schatt(g, r = 1.35) {
  const o = new T.Mesh(boden, weich);
  o.rotation.x = -pi / 2;
  o.position.set(0.035, 0.014, 0.045);
  o.scale.set(r, r * 0.87, 1);
  g.add(o);
}
let spiegel;
export function anprobe(farbe,hut,a){
  if(!spiegel){
    spiegel=new T.WebGLRenderer({antialias:true,alpha:true});
    spiegel.setSize(480,256,false);
    spiegel.domElement.className="spiegel";
    spiegel.domElement.setAttribute("aria-label","Vorschau deiner Figur");
  }
  const raum=new T.Scene(),cam=new T.OrthographicCamera(-1.83,1.83,1,-1,.1,20);
  cam.position.set(1.25,1.72,5);
  cam.lookAt(.09,.8,0);
  const licht=new T.DirectionalLight(0xffe8c4,.9);
  licht.position.set(2,5,4);
  raum.add(licht,new T.HemisphereLight(0xfff4f4,0x7a88ab,1.06),ding(0,farben[farbe],hut,a));
  spiegel.render(raum,cam);
  return spiegel.domElement;
}
function ding(n, c, hut,a={}) {
  const g = gruppe();
  schatt(g);
  const paar = [-1, 1];
  switch (n) {
    case 0: {
      for (const i of paar) {
        ball(g, [dunkel,rot,gold,weiss][a.schuh||0], i * 0.134, 0.106, 0.047, 0.235, 0.21, 0.316).name = "schuh";
        ball(g, weiss, i * 0.134, 0.065, 0.071, 0.244, 0.087, 0.303).name = "sohle";
        ball(g, c, i * 0.26, 0.37, 0, 0.18, 0.34, 0.2, i * 0.35).name = "arm";
        ball(g, weiss, i * 0.312, 0.23, 0.045, 0.157, 0.165, 0.19).name = "hand";
      }
      ball(g, c, 0, 0.372, 0, 0.54, 0.54, 0.46);
      ball(g, weiss, 0, 0.38, 0.185, 0.28, 0.31, 0.12);
      ring(g, 0xff873d, 0, 0.55, 0, 0.56, 0.66, 0.32, 0, pi / 2);
      ball(g, gold, 0, 0.41, 0.25, 0.12, 0.12, 0.06);
      ball(g, [0xffce97,0xc47a53,0x784637,0xffe1cb][a.haut||0], 0, 0.86, 0, 0.78, 0.69, 0.72);
      ball(g, a.haut?[0,0xc47a53,0x784637,0xffe1cb][a.haut]:dunkel, 0, 0.864, 0.15, 0.74, 0.52, 0.49);
      for (const i of paar) {
        ball(g, a.haut?dunkel:weiss, i * 0.136, 0.894, 0.376, 0.089, 0.158, 0.061);
        ball(g, 0xff8180, i * 0.231, 0.81, 0.329, 0.096, 0.05, 0.028);
      }
      ball(g, c, 0, 1.094, -0.055, 0.84, 0.4, 0.8);
      if(hut===3||hut===4){
        for(const i of paar){
          if(hut===3){
            kegel(g,c,i*.27,1.31,-.07,.34,.47,.34,-i*.34);
            kegel(g,0xffb0b4,i*.27,1.31,.027,.19,.26,.19,-i*.34);
          }else{
            for(let j=0;j<4;j++)ball(g,0x49293b,i*(.36-j*.09),1.07+.056*j,.2,.25,.26,.26);
            ball(g,0x49293b,i*.34,1.27,-.11,.38,.38,.38);
          }
        }
      }
      if(a.brille===1)for(const i of paar)ring(g,gold,i*.145,.895,.408,.28,.28,.17);
      if(a.brille===2)box(g,0x152641,0,.91,.411,.62,.165,.08);
      if(a.tier){
        const tier=gruppe(),fell=[0,0xf57733,0xfff6dc,0x8feee3][a.tier];
        ball(tier,fell,0,.16,0,.39,.34,.39);
        ball(tier,fell,0,.37,.07,.51,.44,.45);
        for(const i of paar){
          kegel(tier,fell,i*.16,.56,0,.18,a.tier===2?.44:.23,.16,-i*.21);
          ball(tier,dunkel,i*.1,.395,.277,.046,.079,.034);
          ball(tier,weiss,i*.049,.32,.268,.13,.1,.054);
        }
        ball(tier,dunkel,0,.35,.3,.055,.04,.035);
        ball(tier,fell,.18,.2,-.21,.15,.34,.21,-.64);
        tier.position.set(.62,0,.21);tier.name="tier";g.add(tier);
      }
      else if (hut === 1) {
        for (const i of paar) ball(g, c, i * 0.169, 1.369, -0.068, 0.187, 0.59, 0.185, -i * 0.22);
      } else if (hut === 2) {
        rund(g, gold, 0, 1.25, 0, 0.48, 0.2, 0.48);
        for (let i = 0; i < 5; i++)
          kegel(g, gold, 0.186 * Math.sin(i * 1.257), 1.42, 0.186 * Math.cos(i * 1.257), 0.161, 0.25, 0.164);
      } else {
        ball(g, c, 0, 1.088, 0.29, 0.8, 0.109, 0.46);
        ball(g, gold, 0, 1.31, 0, 0.14, 0.14, 0.14);
        ball(g, weiss, 0, 1.192, 0.3, 0.203, 0.201, 0.102);
        ball(g, gold, 0, 1.192, 0.338, 0.152, 0.151, 0.063);
      }
      break;
    }
    case 1:
      box(g, holz, 0, 0.19, 0, 0.76, 0.33, 0.72);
      box(g, 0xe65c36, 0, 0.48, -0.315, 0.86, 0.83, 0.24);
      box(g, 0xff955c, 0, 0.39, 0.06, 0.82, 0.21, 0.67);
      for (const i of paar) box(g, 0xee7343, i * 0.365, 0.416, 0, 0.17, 0.46, 0.84);
      box(g, weiss, 0, 0.61, -0.097, 0.39, 0.34, 0.19, 0.15);
      break;
    case 2:
      rund(g, 0xcb6241, 0, 0.228, 0, 0.53, 0.456, 0.53);
      rund(g, 0xff9064, 0, 0.405, 0, 0.61, 0.125, 0.61);
      rund(g, holz, 0, 0.72, 0, 0.115, 0.72, 0.115);
      for (let i = 0; i < 9; i++) {
        const a = i * 2.4;
        ball(
          g,
          [0x038566, 0x62ca55, gruen][i % 3],
          0.218 * Math.cos(a),
          1 + (i % 3) * 0.125,
          0.21 * Math.sin(a),
          0.36,
          0.69,
          0.35,
          -Math.cos(a) * 0.88,
          Math.sin(a) * 0.88,
        );
      }
      break;
    case 3:
      rund(g, holz, 0, 0.05, 0, 0.52, 0.1, 0.52);
      rund(g, gold, 0, 0.6, 0, 0.07, 1.15, 0.07);
      teil(g, 5, 0xffffff, 0, 1.075, 0, .98, .44, .98);
      ball(g, gold, 0, 1.31, 0, .16, .13, .16);
      rund(g, weiss, 0, 0.831, 0, 0.94, 0.055, 0.94);
      break;
    case 4:
      ring(g, 0xfc597a, 0, 0.18, 0, 0.96, 0.96, 1, 0, pi / 2);
      for (const i of paar) box(g, weiss, i * 0.35, 0.18, 0, 0.255, 0.259, 0.156);
      break;
    case 5:
      box(g, 0xf7426c, 0, 0.313, 0, 0.62, 0.625, 0.389);
      ring(g, holz, 0, 0.664, 0, 0.3, 0.32, 0.25);
      box(g, gold, 0, 0.308, 0.2, 0.26, 0.26, 0.028, 0.78);
      break;
    case 6:
      rund(g, rot, 0, 0.324, 0, 0.425, 0.643, 0.425);
      for (const i of paar) rund(g, weiss, 0, 0.32 + i * 0.29, 0, 0.44, 0.07, 0.44);
      rund(g, gold, 0, 0.343, 0, 0.43, 0.2, 0.43);
      break;
    case 7:
      box(g, 0x253869, 0, 0.442, 0, 0.63, 0.81, 0.422);
      box(g, dunkel, 0, 0.91, 0, 0.22, 0.164, 0.096);
      for (const i of paar) {
        box(g, 0x5274ae, i * 0.18, 0.448, 0.214, 0.065, 0.76, 0.035);
        ball(g, dunkel, i * 0.22, 0.073, 0, 0.13, 0.144, 0.128);
      }
      box(g, gold, 0, 0.6, 0.24, 0.16, 0.136, 0.03, 0.29);
      break;
    case 8:
      box(g, rot, 0, 0.064, 0, 0.667, 0.129, 0.667);
      kegel(g, 0xff6225, 0, 0.512, 0, 0.54, 0.91, 0.54);
      kegel(g, weiss, 0, 0.646, 0, 0.414, 0.67, 0.414);
      kegel(g, rot, 0, 0.748, 0, 0.291, 0.49, 0.29);
      break;
    case 9:
      ball(g, 0x246133, 0, 0.337, 0, 0.792, 0.68, 0.766);
      for (let i = 0; i < 5; i++) ball(g, 0x82c233, 0, 0.337, 0, 0.812, 0.702, 0.152).rotation.y = i * 0.63;
      break;
    case 10:
      box(g, holz, 0, 0.36, 0, 0.778, 0.72, 0.754);
      for (const i of paar) {
        box(g, 0xffbd62, 0, 0.359, 0.39, 0.91, 0.099, 0.065, i * 0.744);
        for (const j of paar) {
          box(g,0xd68a49,i*.357,.37,j*.34,.09,.76,.09);
          box(g,dunkel,i*.359,.67,j*.344,.1,.08,.098);
        }
      }
      for (let i = 0; i < 3; i++) box(g, 0xe59741, 0, 0.74, i * 0.26 - 0.26, 0.78, 0.06, 0.225);
      break;
    case 11:
      box(g, holz, 0, 0.411, 0, 0.86, 0.71, 0.51);
      box(g, dunkel, 0, 0.435, 0.225, 0.739, 0.55, 0.16);
      box(g, 0x54bed5, 0, 0.45, 0.276, 0.611, 0.4, 0.09);
      for (const i of paar) rund(g, dunkel, i * 0.136, 0.922, 0, 0.035, 0.5, 0.035, -i * 0.59);
      break;
    case 12:
      rund(g, rot, 0, 0.34, 0, 0.555, 0.65, 0.555);
      for (let i = 0; i < 10; i++)
        box(g, weiss, 0.266 * Math.cos(i * 0.628), 0.34, 0.266 * Math.sin(i * 0.628), 0.096, 0.629, 0.094);
      for (let i = 0; i < 15; i++)
        ball(
          g,
          i % 2 ? weiss : gold,
          0.225 * Math.cos(i * 2.4),
          0.69 + 0.07 * (i % 3),
          0.219 * Math.sin(i * 2.4),
          0.21,
          0.24,
          0.232,
        );
      break;
    case 13:
      rund(g, holz, 0, 0.381, 0, 0.695, 0.77, 0.695);
      for (const i of paar) rund(g, dunkel, 0, 0.384 + i * 0.268, 0, 0.72, 0.104, 0.72);
      rund(g,0x5c3729,0,.771,0,.64,.019,.64);
      rund(g,0xbc774b,0,.783,0,.565,.019,.565);
      rund(g,0x493432,.17,.8,0,.11,.035,.11);
      for(let j=0;j<10;j++) {
        const a=j*pi/5;
        box(g,0x78412e,.345*Math.sin(a),.38,.345*Math.cos(a),.018,.74,.018);
      }
      break;
    case 15:
      ball(g, weiss, 0, 0.33, 0, 0.75, 0.715, 0.75);
      ball(g, weiss, 0, 0.813, 0, 0.53, 0.51, 0.53);
      for (const i of paar) ball(g, dunkel, i * 0.098, 0.865, 0.234, 0.064, 0.081, 0.064);
      kegel(g, 0xff7418, 0, 0.777, 0.338, 0.119, 0.26, 0.119, 0, pi / 2);
      rund(g, rot, 0, 0.62, 0, 0.497, 0.113, 0.496);
      rund(g, dunkel, 0, 1.118, 0, 0.42, 0.222, 0.422);
      rund(g, dunkel, 0, 1.026, 0, 0.58, 0.063, 0.58);
      break;
    case 16:
      rund(g, weiss, 0, 0.62, 0, 0.542, 1, 0.54);
      kegel(g, rot, 0, 1.32, 0, 0.56, 0.48, 0.56);
      for (const i of paar) kegel(g, rot, i * 0.29, 0.271, 0, 0.311, 0.58, 0.36, -i * 0.19);
      ball(g, dunkel, 0, 0.77, 0.258, 0.34, 0.34, 0.085);
      ball(g, 0x73edff, 0, 0.77, 0.3, 0.264, 0.261, 0.065);
      break;
    case 17:
      box(g, holz, 0, 0.25, 0, 0.811, 0.45, 0.605);
      rund(g, holz, 0, 0.49, 0, 0.61, 0.806, 0.61, pi / 2);
      for (const i of paar) {
        box(g, gold, i * 0.291, 0.24, 0, 0.093, 0.497, 0.635);
        rund(g, gold, i * 0.291, 0.476, 0, 0.64, 0.096, 0.64, pi / 2);
      }
      box(g, gold, 0, 0.42, 0.321, 0.197, 0.22, 0.054);
      ball(g, dunkel, 0, 0.421, 0.355, 0.066, 0.116, 0.032);
      break;
    case 18:
      rund(g, weiss, 0, 0.45, 0, 0.093, 0.91, 0.092);
      rund(g, 0xff4785, 0, 0.965, 0, 0.784, 0.198, 0.776, 0, pi / 2);
      ring(g, weiss, 0, 0.963, 0.104, 0.69, 0.69, 0.297);
      ball(g, gold, 0, 0.966, 0.126, 0.221, 0.224, 0.075);
      break;
    case 20: { // Kronenente
      ball(g, 0xffb300, 0, .45, -.09, .96, .78, 1.03);
      ball(g, 0xffdf28, 0, .94, .13, .94, .88, .9);
      for (const i of paar) {
        ball(g, 0xffdf28, i*.452, .49, -.08, .23, .39, .64).name="fluegel";
        ball(g, 0xff7c1e, i*.22, .102, .06, .38, .14, .57).name="fuss";
        ball(g, weiss, i*.187, 1.056, .496, .24, .292, .15);
        ball(g, dunkel, i*.179, 1.06, .56, .136, .183, .075);
        ball(g, weiss, i*.179+.025, 1.098, .597, .044, .054, .035);
        ball(g, 0xff8d70, i*.319, .91, .434, .133, .078, .072);
      }
      ball(g, 0xff6018, 0, .847, .596, .48, .144, .38).name="schnabel";
      ball(g, 0xff9023, 0, .91, .593, .54, .15, .42);
      rund(g, 0xfa562f, 0, 1.363, .08, .442, .119, .443);
      for (let i=0;i<5;i++)
        kegel(g, gold, .156*Math.cos(i*1.257), 1.516, .08+.156*Math.sin(i*1.257), .182,.27,.162);
      break;
    }
    case 21: { // Banane mit drei abgeknickten Schalen
      for (let i=0;i<3;i++) {
        const a=i*pi*2/3;
        const arm=gruppe();
        arm.rotation.y=a;
        g.add(arm);
        ball(arm,0xffc300,0,.103,.251,.23,.155,.6,0,.14);
        ball(arm,0xfff6a7,0,.157,.22,.175,.072,.54,0,.14);
        ball(arm,holz,0,.056,.52,.088,.075,.09);
      }
      rund(g,0xffdb12,0,.245,0,.163,.446,.157,-.22);
      ball(g,holz,-.05,.48,0,.148,.088,.13);
      break;
    }
    case 22: { // Fliegende Sahnetorte
      rund(g,0xdd6e27,0,0,0,.84,.22,.84);
      rund(g,weiss,0,.13,0,.85,.12,.85);
      for(let i=0;i<7;i++) ball(g,weiss,Math.cos(i*.898)*.31,.212,Math.sin(i*.898)*.31,.205,.175,.205);
      ball(g,rot,0,.27,0,.25,.25,.25);
      break;
    }
    case 100: // Markierungsboje
      rund(g,0x25405c,0,.1,0,.73,.2,.73);
      ball(g,rot,0,.36,0,.78,.58,.78);
      rund(g,weiss,0,.41,0,.79,.13,.79);
      rund(g,rot,0,.73,0,.19,.28,.19);
      ring(g,gold,0,.93,0,.26,.28,.25);
      break;
    case 101: // Kühlbox mit Verschlüssen
      box(g,0x327dd1,0,.28,0,.85,.56,.63);
      box(g,weiss,0,.61,0,.89,.14,.69);
      box(g,0x7de7f2,0,.7,0,.67,.04,.46);
      for(const i of paar)box(g,0x162f50,i*.26,.51,.33,.105,.18,.064);
      break;
    case 102: // Geflochtener Hummerkorb
      for(let i=0;i<4;i++)rund(g,i%2?0xc58542:0xedb958,0,.08+i*.16,0,.84,.14,.84);
      for(let i=0;i<8;i++)box(g,holz,.4*Math.sin(i*pi/4),.34,.4*Math.cos(i*pi/4),.06,.65,.06);
      rund(g,0x4c2d27,0,.64,0,.41,.03,.41);
      ring(g,0xf7ce7b,0,.67,0,.51,.51,.5,0,pi/2);
      break;
    case 103:
      rund(g,dunkel,0,.09,0,.74,.18,.74);
      for(const i of paar)box(g,gold,i*.33,.37,0,.085,.56,.12);
      rund(g,0x294657,0,.68,0,.66,.48,.66,0,pi/2);
      rund(g,0xffe389,0,.68,.25,.53,.06,.53,0,pi/2);
      ball(g,weiss,0,.68,.28,.36,.36,.09);
      break;
    case 104:
      ball(g,0x65cad1,0,.32,0,.63,.61,.61);
      ring(g,0x197c94,-.28,.36,0,.36,.37,.32);
      rund(g,0x65cad1,.32,.43,0,.14,.39,.14,-.67);
      rund(g,0x197c94,0,.61,0,.43,.07,.43);
      ball(g,gold,0,.69,0,.15,.13,.15);
      break;
    case 105:
      rund(g,0xbc573a,0,.2,0,.54,.4,.54);
      rund(g,0xf69c56,0,.4,0,.64,.1,.64);
      ball(g,0x288a53,0,.79,0,.32,.92,.33);
      for(const i of paar){
        ball(g,0x53bb68,i*.22,.76+i*.07,0,.19,.45,.21,-i*.6);
        ball(g,0xff688c,i*.31,.95+i*.07,0,.15,.12,.16);
      }
      break;
    case 106:
      box(g,0xf85934,0,.29,0,.82,.56,.43);
      box(g,dunkel,0,.63,0,.48,.13,.1);
      rund(g,dunkel,-.15,.29,.22,.39,.05,.39,0,pi/2);
      rund(g,0x637684,-.15,.29,.25,.22,.04,.22,0,pi/2);
      box(g,0xffdf86,.2,.4,.22,.25,.095,.05);
      for(const i of paar)ball(g,weiss,.2+i*.076,.2,.25,.11,.11,.08);
      rund(g,0xd3deeb,.28,.8,-.11,.028,.55,.028,-.26);
      break;
    case 107:
      ball(g,0x19625f,0,.24,0,.89,.53,.58);
      for(const i of paar){
        ring(g,holz,0,.48,i*.11,.42,.32,.23);
        box(g,0xe6ac55,i*.21,.25,0,.066,.44,.55);
      }
      box(g,weiss,.15,.36,.27,.19,.14,.04,.24);
      break;
    case 108: // Kleine Truhe mit Smaragd
      box(g,0x602c32,0,.14,0,.52,.28,.39);
      box(g,0xd88132,0,.32,0,.54,.12,.4);
      for(const i of paar)box(g,gold,i*.17,.19,0,.055,.4,.42);
      box(g,gold,0,.22,.21,.11,.13,.04);
      box(g,0x43ffcf,0,.43,0,.13,.13,.13,pi/4);
      break;
    case 19:
      ball(g, weiss, 0, 0.332, 0, 0.42, 0.67, 0.42);
      ball(g, 0xd93c50, 0, 0.692, 0, 0.96, 0.53, 0.96);
      for (let i = 0; i < 6; i++)
        ball(
          g,
          weiss,
          0.328 * Math.cos((i * pi) / 3),
          0.883,
          0.328 * Math.sin((i * pi) / 3),
          0.159,
          0.063,
          0.158,
        );
      for (const i of paar) ball(g, dunkel, i * 0.065, 0.31, 0.191, 0.049, 0.139, 0.047);
      break;
    case 14:
      rund(g, holz, 0, 0.42, 0, 0.202, 0.84, 0.199);
      for (let i = 0; i < 3; i++)
        kegel(g, [0x146146, gruen, 0x89d649][i], 0, 0.768 + i * 0.361, 0, 1.12 - i * 0.22, 1, 1.13 - i * 0.22);
      break;
  }
  return g;
}
// Unbewegliche Teile nach Geometrie bündeln. Auch der Markt bleibt bei wenigen Zeichenaufrufen.
const leiste = new T.BoxGeometry();
function bündeln(src) {
  src.updateMatrixWorld(true);
  // Pro Hindernis nur die betroffenen Instanzen verändern. Kein zweiter Renderpass.
  const hindernisse=new Map();
  const sammlung = new Map(),
    g = gruppe();
  src.traverse((o) => {
    if (!o.isMesh) return;
    // In der Nahansicht nur die sichtbaren Inselviertel zeichnen.
    const pos = o.matrixWorld.elements;
    // Dünne Leisten brauchen keine 108 Dreiecke für die Rundung.
    if(mobil && o.geometry===formen[0] && Math.min(o.scale.x,o.scale.y,o.scale.z)<.15)
      o.geometry=leiste;
    const key = [o.geometry.id, o.userData.ufer, Math.floor((pos[12] + 12) / 6), Math.floor((pos[14] + 12) / 6)].join(":");
    if (!sammlung.has(key)) sammlung.set(key, []);
    sammlung.get(key).push(o);
  });
  for (const teile of sammlung.values()) {
    const geo = teile[0].geometry;
    if (!geo.boundingBox) geo.computeBoundingBox();
    const obj = new T.InstancedMesh(geo, geo === boden ? weich : lack(), teile.length);
    if (geo.attributes.color) obj.material.vertexColors = true;
    if (geo!==boden && teile[0].material.map) {
      obj.material.dispose();
      obj.material=teile[0].material.clone();
    }
    obj.castShadow = obj.receiveShadow = geo !== boden;
    const grenzen = new T.Box3(),
      teilBox = new T.Box3();
    obj.userData.grenzen = grenzen;
    obj.userData.ufer = teile[0].userData.ufer;
    if (geo!==boden) obj.userData.masken = teile.map(o => o.userData.maske);
    teile.forEach((o, i) => {
      grenzen.union(teilBox.copy(geo.boundingBox).applyMatrix4(o.matrixWorld));
      obj.setMatrixAt(i, o.matrixWorld);
      const ort=o.userData.ort;
      if(ort && geo!==boden){
        // Auch abgesenkte Teile unterhalb ihrer ursprünglichen Höhe berücksichtigen.
        grenzen.min.y=Math.min(grenzen.min.y,0);
        if(!hindernisse.has(ort)) hindernisse.set(ort,{...ort,h:0,f:1,teile:[]});
        const block=hindernisse.get(ort);
        block.h=Math.max(block.h,teilBox.max.y);
        block.teile.push({obj,i,original:o.matrixWorld.elements});
      }
      if (geo !== boden) obj.setColorAt(i, o.material.color);
    });
    obj.frustumCulled = false;
    g.add(obj);
  }
  g.userData.bloecke=[...hindernisse.values()];
  return g;
}
function freistellen(welt,cam,p,dt,aktiv,ruhig){
  const x=cam.position.x-p.x,z=cam.position.z-p.z;
  const dist=Math.max(.01,Math.hypot(x,z)), steigung=(cam.position.y-.36)/dist;
  for(const block of welt.userData.bloecke){
    const a=block.x-p.x,b=block.z-p.z;
    // Niedriger, offener Grundriss. Nur unmittelbar vor der Figur sanft absenken.
    const basis=block.mauer ? Math.min(1,1.85/block.h) : 1;
    if(block.f===basis && (!aktiv || a*a+b*b>49)) continue;
    const tiefe=(a*x+b*z)/dist;
    const seite=Math.abs(a*z-b*x)/dist;
    const anteil=aktiv ? Math.max(0,Math.min(1,(1.42-seite)*2,(tiefe-.08)*2.4,(dist+.8-tiefe)*2)) : 0;
    const frei=Math.min(basis,(.24+Math.max(0,tiefe-.58)*steigung)/block.h);
    const ziel=basis+(frei-basis)*anteil*anteil*(3-2*anteil);
    if(block.f===ziel) continue;
    block.f+=(ziel-block.f)*(ruhig.matches || !block.bereit ? 1 : 1-Math.exp(-dt*18));
    block.bereit=true;
    if(Math.abs(block.f-ziel)<.003) block.f=ziel;
    for(const {obj,i,original} of block.teile){
      const m=obj.instanceMatrix;
      for(let j=1;j<16;j+=4) m.array[i*16+j]=original[j]*block.f;
      m.needsUpdate=true;
    }
  }
}
function ausbau(g,n,a,plan) {
  const {dach,tuer}=architektur(n,a);
  const [putz,sockel,leiste,licht]=[
    [0xffefce,0x188885,0xbb7244,0xffdd91],[0xe8c9f4,0x652781,0xc05196,0xffb3e2],
    [0xa7ced8,0x164164,0x416279,0xffbe34],[0xffdeb0,0x27543e,0x77462f,0xed5842],
    [0x78294e,0x301931,0xa87a45,0xffdc89],[0x65cbdb,0x1f4879,0xde474b,0xffdf59],
    [0xbf9469,0x664831,0x48352d,0xffac45],[0xa6def6,0x21527c,0x5387aa,0xe1ffff],
    [0x546275,0x24253c,0x36344b,0x4bffed],[0x995432,0x4a2d29,0x562829,0xffc250],
    [0xffbbcf,0x843160,0xfc6295,0xfff5c4],[0x594874,0x252642,0x352c51,0x56ece7]
  ][n];
  const drinnen=(x,z)=>dach.some(([l,t,r,b])=>x>=l&&x<=r&&z>=t&&z<=b);
  // Offene Türpfosten halten den Blick entlang des Ganges frei.
  const waende=new Set(plan.filter(t=>t.typ===-17||t.typ===-18).map(t=>t.x+","+t.z));
  for(const id of tuer){
    const [x,z]=id.split(",").map(Number);
    if(!drinnen(x,z))continue;
    const quer=waende.has((x-1)+","+z)&&waende.has((x+1)+","+z);
    if(!quer&&!(waende.has(x+","+(z-1))&&waende.has(x+","+(z+1))))continue;
    const ab=g.children.length, ort={x,z,mauer:true};
    for(const d of [-1,1]){
      const u=x+(quer?d*.49:0),v=z+(quer?0:d*.49);
      box(g,leiste,u,1.29,v,quer?.11:1.05,2.58,quer?1.05:.11);
      box(g,licht,u,2.27,v,quer?.12:1.07,.32,quer?1.07:.12);
    }
    for(let i=ab;i<g.children.length;i++)g.children[i].userData.ort=ort;
  }
  return function wand(x,z,typ){
    const innen=drinnen(x,z);
    if(typ===-1&&!innen)return false;
    const quer=typ===-17||typ===-1&&Math.abs(z)===a;
    const h=innen?4.67:n===7||n===11?2.8:2.14;
    const i=quer?x:z;
    function platte(c,y,w,d,t=1){
      box(g,c,x,y,z,quer?w:t,d,quer?t:w);
    }
    platte(putz,h/2,1,h,.92);
    platte(sockel,.47,1,.94);
    platte(leiste,.95,1,.09,1.018);
    // Die Abdeckung liegt über der Wand, damit beide Oberseiten nicht flimmern.
    platte(leiste,h-.09,1,.26);
    if(!innen && (n===11||n===7)){
      kegel(g,n===7?0xd9fbff:0x9175bf,x,h,z,.97,1+Math.abs(i%3)*.6,.97);
    } else if(n===3||n===5){
      for(let j=-2;j<=2;j++){
        box(g,j%2?0xfff1c6:licht,x+(quer?j*.2:0),2.36,z+(quer?0:j*.2),quer?.20:1.6,.25,quer?1.6:.20);
      }
      platte(sockel,1.55,.94,.98,.96);
      platte(leiste,1,.98,.09,1.24);
      for(let j=0;j<4;j++)platte(putz,1.26+j*.17,.84,.06,.98);
    } else if(n===11){
      platte(leiste,1.95,.58,2.02,.96);
      for(const d of [-1,1]){
        const u=x+(quer?0:d*.5),v=z+(quer?d*.5:0);
        kegel(g,licht,u,2.18,v,.41,.82,.41);
        kegel(g,0x387e9a,u,1.55,v,.41,.46,.41,0,pi);
        if(i%2===0)box(g,0xe59b54,u,3.4,v,quer?1.01:.13,.14,quer?.13:1.01);
      }
    } else if(n===9||n===6){
      for(let j=1;j<h-.28;j+=.35)platte(leiste,j,.99,.027,.96);
      if(i%2===0)platte(sockel,h/2,.17,h,1.04);
      if(n===6 && innen){
        platte(0x642732,2.43,.70,2.48,.97);
        platte(0xffc95e,1.33,.71,.13,.99);
        platte(0xffc95e,2.48,.18,1.09,.99);
        platte(0xffc95e,2.71,.56,.16,1);
      }
      if(n===9&&i%2){
        for(const d of [-1,1])for(const [c,r] of [[leiste,.74],[0x26879e,.55]]){
          const k=r===.74?.5:.55;
          const o=rund(g,c,x+(quer?0:d*k),1.54,z+(quer?d*k:0),r,.11,r);
          if(quer)o.rotation.x=pi/2;else o.rotation.z=pi/2;
        }
      }
    } else if(n===10){
      platte(i%2?0xfef2da:leiste,2.6,.97,3.24,.94);
      platte(licht,1.21,1,.20,1.01);
    } else if(n===8||n===2||n===7){
      platte(sockel,1.67,.89,1.07,.97);
      platte(i%3?0x447893:0x203754,1.68,.78,.89,.99);
      platte(licht,1.25,.78,.06,1);
      if(innen)platte(licht,3.81,.91,.08,.99);
    } else if(n===0){
      platte(0xfffcdb,2.21,.98,2.36,.98);
      platte(0x4eb6bf,2.21,.84,2.17,1);
      platte(0xfffcdb,2.21,.85,.08,1.02);
      platte(0xfffcdb,2.21,.08,2.2,1.02);
      platte(leiste,1.07,.98,.11,1.19);
    } else if(i%3===0){
      platte(leiste,h/2,.23,h,1.03);
      platte(licht,1.67,.16,.51,1.13);
    } else if(innen){
      platte(leiste,2.13,.84,1.73,.96);
      platte(sockel,2.13,.74,1.61,.98);
      platte(i%2?0x4b7993:0xc27067,2.13,.62,1.44,1.012);
      for(const d of [-1,1]){
        const u=x+(quer?0:d*.5),v=z+(quer?d*.5:0);
        ball(g,licht,u,2.39,v,.33,.33,.33);
        if(n===4){
          for(let j=0;j<3;j++)box(g,leiste,u,1.63+j*.13,v,quer?.52-j*.13:.06,.069,quer?.06:.52-j*.13);
        } else box(g,0xeee0ff,u,1.89,v,.33,.33,.33,pi/4,pi/4);
      }
    }
    return true;
  };
}
// Beide Treppenläufe teilen sich die Geometrie der Karte. Das OG zeigt
// den gleichen Lauf durch eine Öffnung im Boden von oben.
function treppenBauen(g,n){
  const metall=0x203853, messing=0xf4ae48;
  for(const og of [0,1])for(const d of [-1,1]){
    const teil=gruppe();
    teil.position.x=d*6.5;
    if(d<0)teil.rotation.y=pi;
    g.add(teil);
    const licht=og?0x57f4ed:0xffd657;
    const basis=-geschosshoehe*og;
    const stahl=[2,7,8,12].includes(n);
    const holz=stahl?0x476680:0x925038;
    for(let j=0;j<16;j++){
      const z=1.625+j*.25,y=basis+(j+1)*.2;
      box(teil,holz,0,y-.115,z,2.02,.23,.252);
      box(teil,j%4?messing:licht,0,y-.024,z-.117,2.01,.048,.032);
      box(teil,n===4?0x9e2341:stahl?0x195471:0x27506b,0,y+.008,z,1.4,.015,.23);
      for(const k of [-1,1]){
        box(teil,messing,k*.69,y+.019,z,.036,.012,.23);
        if(j%3===0)box(teil,metall,k*1.05,y+.42,z,.071,.87,.071);
        if(j%4===1)box(teil,licht,k*.17,y+.026,z,.39,.015,.065).rotation.y=k*.47;
      }
    }
    for(const k of [-1,1]){
      box(teil,metall,k*1.5,basis+1.55,3.5,.96,3.19,4);
      box(teil,licht,k*1.5,basis+3.18,3.5,.98,.07,4.01);
      box(teil,messing,k*1.05,basis+2.54,3.5,.1,.1,5.13,0,-Math.atan(.8));
      const z=og?5.65:1.35;
      box(teil,metall,k*1.43,.89,z,.28,1.78,.28);
      box(teil,licht,k*1.43,1.66,z,.31,.17,.31);
      ball(teil,messing,k*1.43,1.9,z,.27,.27,.27);
    }
    if(og){
      box(teil,metall,0,-1.66,1.5,2.08,3.32,.08);
      box(teil,licht,0,.39,1.5,2.12,.09,.09);
      for(const k of [-1,0,1])box(teil,metall,k,.2,1.5,.07,.45,.08);
    }else{
      box(teil,metall,0,1.6,5.5,2,3.2,.08);
      schild(teil,"1. OG", "#ffa940",0,3.63,5.35,2.1,.77,pi);
    }
    schild(teil,og?"EG ↓":"OG ↑",og?"#41ffea":"#ffce48",1.47,1.16,og?5.83:1.17,1.11,.57,og?0:pi);
    teil.traverse(o=>{
      if(!o.isMesh)return;
      o.userData.ufer=5+og;
      if(!og && (Math.abs(o.position.x)>1.25 || o.position.z>5.3))
        o.userData.ort={x:d*(6.5+o.position.x),z:d*o.position.z};
    });
  }
}
import {bauen} from "./stadt.mjs?v=f9b10c4c9d5f";
function insel(n, platz, haus, menue, radius, plan, og=0,nummern) {
  const a = menue ? 8 : radius;
  const stadt=platz&&!menue&&!haus&&n===6;
  const frei= !platz && !menue && !haus;
  const hotel=frei && n===4;
  const belag = pflaster(n, a, frei,og);
  const werkzeug={box,rund,kegel,ball,ring};
  const {merken, abschliessen} = garderobe(nummern);
  const g = gruppe(),
    [, , rand, grund, akzent] = welten[n],
    stil = haus?.stil ?? 0;
  const teppich = [0x148779, 0xca4c75, 0x498de1][stil];
  if(frei){
    if(og!==2)treppenBauen(g,n);
    if(hotel)hoteldekor(g,a,og,werkzeug);
    else if(!og)auslagen(g,n,a,werkzeug,schild);
    else horizont(g,n,a,og,werkzeug);
  }
  else box(g, rand, 0, -0.69, 0, 2 * a + 1.2, 1.272, 2 * a + 1.2);
  for (let x = -a; x <= a; x++)
    for (let z = -a; z <= a; z++) {
      let farbe = grund;
      if (n === 4 && (x === 0 || z === 0)) farbe = 0xb92149;
      if (n === 3 && (x === 0 || z === 0)) farbe = 0xb7dcba;
      if (n === 1 && Math.abs(x) === Math.abs(z)) farbe = 0x8bb9dd;
      if (n === 5 && Math.abs(x) < 3 && Math.abs(z) < 3) farbe = (x + z) % 2 ? 0xe2564e : 0xffe6ac;
      if (n === 6 && (x % 3 === 0 || z % 3 === 0)) farbe = 0xddb97f;
      if (n === 7 && !(z % 3)) farbe = 0x8dd2f1;
      if (n === 8 && !(x % 3)) farbe = 0xac715a;
      if (n === 9 && !(z % 3)) farbe = 0xd99e5e;
      if (n === 10 && (x + z) % 2) farbe = 0xffafa9;
      if (n === 11 && !(x % 3)) farbe = 0x977791;
      if(stadt)farbe=Math.abs(x)<=1?0xbda48c:Math.abs(x)===2?0xf3d397:Math.abs(z)%5===0?0xd3b9a2:0x61af71;
      if(haus)farbe=[0xe8be91,0xedd2bf,0xaaccd3][stil]||grund;
      const c = new T.Color(farbe).multiplyScalar(0.93 + 0.07 * ((x * z + x + z) & 1));
      belag.feld(x, z, c.getHex());
    }
  if(menue) plan=karte(n,a,true).teile;
  const wand=hotel?hotelwand(g,a,og,werkzeug):frei&&(og||n===hafen)?innenwand(g,n,a,og,werkzeug):frei&&n!==hafen&&ausbau(g,n,a,plan);
  for (const { x, z, typ, winkel, w=0 } of plan) {
    const ab = g.children.length;
    if(typ===-19)continue;
    const mauer=wand && [-17,-18,-1].includes(typ) && wand(x,z,typ);
    if(mauer) merken(g,ab,"Wand",hotel?"Wand":"Wand"+typ);
    else if (typ > 0) {
      const o = ding(
        haus
          ? [
              [1, 2, 3, 11],
              [1, 5, 3, 11],
              [4, 2, 1, 7],
            ][stil][(x + z + 16) % 4]
          : typ,
      );
      o.position.set(x, 0, z);
      g.add(o);
    } else if(!hotel && typ<=-34){
      const {modell,name}=sammelstueck(n,-34-typ,werkzeug);
      modell.position.set(x,0,z);
      modell.rotation.y=(winkel||0)*pi/180;
      g.add(modell);
      const nummer=kostuem({x,z,typ});
      merken(g,ab,name,nummer,nummer);
    } else if(hotel && typ<=-32){
      const {modell,name}=inventar(typ,werkzeug);
      modell.position.set(x,0,z);
      modell.rotation.y=w*pi/2;
      g.add(modell);
      const nummer=kostuem({x,z,typ});
      merken(g,ab,name,nummer,nummer);
    } else if(typ<=-26) {
      const {modell,name}=typ<=-32?einzelstueck(n,typ,werkzeug):typ===-31?ausstellungsstueck(n,werkzeug):fundstueck(n,-26-typ,werkzeug);
      modell.position.set(x,0,z);
      if(winkel)modell.rotation.y=winkel*pi/180;
      g.add(modell);
      const nummer=kostuem({x,z,typ});
      merken(g,ab,name,nummer,nummer);
    } else if(typ<=-20) {
      const id=-20-typ;
      const nummer=kostuem({x,z,typ}),stil=(nummer-200)%3;
      const o=requisit(n,id,stil,werkzeug);
      // Sitzmöbel zur Gruppe drehen, die Front eines Schranks zum Gang.
      if(winkel!==undefined)o.rotation.y=winkel*pi/180;
      else if(hotel && w)o.rotation.y=w*pi/2;
      else if(n===4 && Math.abs(x)<4 && Math.abs(z)<5){
        if(id===5)o.rotation.y=z<0?1.18:.72;
        if(id===0)o.rotation.y=-pi/2;
      }else if([0,1,2,4,5].includes(id)){
        const wand=plan.find(t=>(t.typ===-17||t.typ===-18)&&Math.abs(x-t.x)+Math.abs(z-t.z)===1);
        if(wand)o.rotation.y=Math.atan2(x-wand.x,z-wand.z);
      }
      o.position.set(x,0,z);
      g.add(o);
      const name=reise[n].dinge[id];
      merken(g,ab,name,nummer,nummer);
    } else if(typ===-14){
      // Fischkiste auf Eis mit Metallbeschlägen.
      box(g,0x125972,x,.21,z,.88,.42,.78);
      box(g,0xb6f5ef,x,.44,z,.81,.06,.69);
      for(const j of [-1,1]){
        box(g,0x259594,x,.43,z+j*.37,.94,.12,.08);
        box(g,0x259594,x+j*.43,.43,z,.08,.12,.82);
        box(g,0xffcf73,x,.26,z+j*.39,.37,.08,.03);
      }
      for(let j=-1;j<=1;j++){
        const t=z+j*.2,d=j===0?-1:1;
        ball(g,j===0?0xff865c:0x5896c9,x,.51,t,.51,.14,.167);
        kegel(g,0x37536b,x-.253*d,.51,t,.18,.19,.17,-d*pi/2);
        ball(g,dunkel,x+.142*d,.566,t,.054,.052,.054);
      }
    } else if(typ===-15){
      // Lotsenfeuer mit Kupferdach und Glaslaterne.
      rund(g,0x263751,x,.11,z,.92,.22,.92);
      rund(g,rot,x,.61,z,.61,.91,.61);
      for(const y of [.42,.83])rund(g,weiss,x,y,z,.63,.18,.63);
      rund(g,dunkel,x,1.08,z,.85,.11,.85);
      rund(g,0xffdc73,x,1.3,z,.51,.41,.51);
      for(const i of [-1,1])for(const j of [-1,1])rund(g,dunkel,x+i*.23,1.3,z+j*.23,.056,.45,.056);
      kegel(g,0x13858a,x,1.63,z,.94,.34,.94);
      ball(g,gold,x,1.82,z,.15,.15,.15);
    } else if(typ===-16){
      // Strandhafer und kleine Blüten in alten Holzkübeln.
      rund(g,holz,x,.28,z,.82,.56,.82);
      for(const y of [.11,.48])rund(g,0x364953,x,y,z,.85,.064,.85);
      for(let j=0;j<9;j++){
        const a=j*2.4;
        const blatt=ball(g,[0x519542,0x9aba42,0x178965][j%3],x+.19*Math.sin(a),.72,z+.19*Math.cos(a),.14,.69,.17);
        blatt.rotation.set(.68*Math.cos(a),0,-.68*Math.sin(a));
        if(j%2)ball(g,j%3?0xff715c:gold,x+.25*Math.sin(a),1.02,z+.25*Math.cos(a),.16,.14,.16);
      }
    } else if (typ===-10) {
      // Wellblech der Werkstatt mit beleuchtetem Fenster, Fallrohr und Vordach.
      box(g,0x32566a,x,1.16,z,1,2.32,1);
      box(g,0x1c374b,x,2.35,z,1.02,.13,1.15);
      for(const d of [-1,1]) {
        box(g,0x152c3d,x,1.53,z+d*.506,.9,.73,.03);
        for(const f of [-1,0,1]) box(g,0xffce80,x+f*.285,1.53,z+d*.526,.237,.57,.015);
        box(g,gold,x,2,z+d*.53,1,.09,.17);
        box(g,0x8da6b4,x+d*.48,1.12,z,.08,2.22,.14);
      }
    } else if (typ===-11) {
      for(let i=0;i<3;i++) {
        const y=i*.26;
        for(const j of [-1,0,1]) box(g,holz,x+j*.36,y+.1,z,.15,.19,.88);
        for(let j=-2;j<=2;j++) box(g,0xc99354,x,y+.21,z+j*.19,.93,.07,.16);
      }
      for(const j of [-1,1]) box(g,0x29594c,x+j*.28,.39,z,.047,.81,.97);
    } else if (typ===-12) {
      rund(g,0xc3d2d0,x,1,z,.94,1.95,.94);
      for(const y of [.15,1.46,1.9]) rund(g,0x35526b,x,y,z,.99,.09,.99);
      rund(g,rot,x,1.29,z,.965,.17,.965);
      rund(g,0x3f5860,x,2.05,z,.23,.18,.23);
      schild(g,"07","#ffad41",x,.82,z+.48,.48,.24);
    } else if (typ===-13) {
      box(g,0x9d4536,x,.72,z,.94,1.44,1);
      for(const d of [-1,1]) {
        box(g,0x3c262d,x+d*.43,.73,z,.08,1.5,1.02);
        box(g,0xb96042,x,.73,z+d*.48,.89,1.45,.06);
        for(let j=-1;j<=1;j++) box(g,0x57353a,x+j*.3,.72,z+d*.51,.036,1.43,.04);
      }
      box(g,0xffb843,x,1.43,z,1,.09,1);
    } else if (typ === -6) {
      // Stapler mit Schutzdach, Hubmast und zwei Gabeln.
      box(g,gold,x,.34,z-.09,.82,.53,.72);
      box(g,dunkel,x,.66,z-.15,.46,.21,.33);
      box(g,gold,x,1.14,z-.13,.88,.1,.68);
      for (const i of [-1,1]) {
        for (const j of [-1,1]) rund(g,dunkel,x+i*.39,.18,z+j*.25,.35,.14,.35,pi/2);
        box(g,dunkel,x+i*.32,.8,z-.32,.06,.65,.07);
        box(g,dunkel,x+i*.24,.64,z+.26,.07,1.24,.08);
        box(g,dunkel,x+i*.24,.12,z+.39,.1,.06,.34);
      }
      ball(g,rot,x,1.25,z-.16,.15,.15,.15);
    } else if (typ === -7) {
      for (const y of [.07,.84]) rund(g,0xc5864c,x,y,z,.94,.13,.94);
      for (let i=0;i<5;i++) rund(g,i===2 ? gold : 0x204058,x,.2+i*.13,z,.76,.143,.76);
      rund(g,dunkel,x,.92,z,.2,.035,.2);
    } else if (typ === -8) {
      box(g,0x23788a,x,.56,z,.74,1.12,.54);
      for (const i of [-1,1]) {
        ring(g,0xff582d,x,.69,z+i*.31,.82,.82,.74);
        for(const j of [-1,1]) box(g,weiss,x+j*.3,.69,z+i*.31,.218,.15,.2);
      }
    } else if (typ === -9) {
      for (let j=0;j<3;j++) ring(g,j===1 ? 0x394758 : 0x1f283a,x,.15+j*.24,z,.91,.91,1,0,pi/2);
      box(g,gold,x,.42,z,.12,.84,.93);
    } else if (typ === -4 || typ === -5) {
      const index = Math.abs(Math.floor(Math.abs(x)/6)+Math.floor(Math.abs(z)/6)*2+(x<0?1:0)+(z<0?2:0))%4;
      const farbe = [0xe85638,0x138997,0x3752a6,0xf8a328][index];
      const k = gruppe();
      k.position.set(x,0,z);
      if (typ===-5) k.rotation.y=pi/2;
      box(k,farbe,0,.68,0,1,1.36,.96);
      for (const seite of [-1,1]) {
        for (const u of [-.37,-.12,.12,.37]) box(k,farbe,u,.68,seite*.477,.08,1.25,.055);
        box(k,dunkel,0,.07,seite*.48,1,.09,.05);
        box(k,weiss,.24,1.02,seite*.51,.31,.15,.018);
        box(k,weiss,seite*.49,.68,.22,.035,1.15,.04);
      }
      box(k,farbe,0,1.36,0,1,.07,1);
      for (const seite of [-1,1]) {
        schild(k,["A9","B2","C4","D6"][index],bezirke[index][2],0,.79,seite*.515,.67,.335,seite>0 ? 0 : pi);
        for(const j of [-1,1]) {
          box(k,0x36475b,seite*.499,.69,j*.31,.041,1.29,.038);
          box(k,0xbcc6c9,seite*.519,.64,j*.31,.038,.045,.16);
          box(k,dunkel,j*.43,1.34,seite*.465,.13,.1,.11);
        }
      }
      g.add(k);
      const name = "Container " + ["Rot","Türkis","Blau","Gelb"][index];
      merken(g,ab,name,name+typ);
    } else if (typ === -2) {
      box(g, 0x15cdd9, x, 0.009, z, 1, 0.034, 1);
      for (let i = 0; i < 3; i++)
        box(g, 0x97fffa, x + Math.sin(i + x) * 0.22, 0.032, z + i * 0.24 - 0.3, 0.22, 0.01, 0.033);
    } else if (typ === -3) {
      box(g, 0xffc47a, x, 0.52, z, 0.97, 1.04, 0.98);
      kegel(g, 0xb94826, x, 1.36, z, 1.57, 0.91, 1.57).rotation.y = 0.785;
      box(g, holz, x, 0.34, z + 0.49, 0.34, 0.68, 0.046);
    } else {
      let h = frei ? .38 : z === -a ? 1.66 : z === a ? 0.37 : 0.69;
      box(g, rand, x, h / 2, z, 1, h, 1);
      box(g, weiss, x, h, z, 1, 0.094, 1);
      if (Math.abs(x)<a && Math.abs(z)<a) {
        const hecke = [0, 6, 11].includes(n);
        box(g, hecke ? 0x219e75 : rand, x, h+.04, z, .91, .12, .91);
        if (hecke) {
          for (const j of [-1,1])
            ball(g, j<0 ? 0x69ce57 : 0x38b860, x+j*.18, h+.105, z+j*.13, .55, .22, .69, 0, .12);
        } else {
          box(g, akzent, x, h+.11, z, .36, .035, .36).rotation.y = pi/4;
        }
      }
      if (!frei && n!==hafen && z === -a && x % 3) box(g, n === 4 ? gold : 0x66c3de, x, 1, z + 0.51, 0.775, 0.866, 0.06);
      if (n === 3 && Math.abs(x) < a && Math.abs(z) < a)
        for (let j = -1; j <= 1; j++)
          for (const k of [-1, 1])
            rund(g, k === 1 ? rot : gold, x + j * 0.29, h + 0.212, z + k * 0.237, 0.219, 0.35, 0.219);
    }
    const ort={x,z,mauer};
    for(let i=ab;i<g.children.length;i++) g.children[i].traverse(o=>{
      if(o.isMesh) o.userData.ort=ort;
    });
    if(mauer) continue;
    if (typ>0) merken(g,ab,dinge[typ],typ,typ);
    else if (typ===-1) {
      const innen=Math.max(Math.abs(x),Math.abs(z))<a;
      const name=innen ? [0,6,11].includes(n) ? "Hecke" : n===3 ? "Marktstand" : "Mauer"
        : frei ? n===hafen ? "Kaimauer" : "Brüstung" : z===-a ? x%3 ? "Fenster" : "Fassade" : z===a ? "Brüstung" : "Randstein";
      merken(g,ab,name);
    } else if (typ>-20 && typ!==-4 && typ!==-5) {
      merken(g,ab,({2:"Pool",3:"Hütte",6:"Stapler",7:"Kabelrolle",8:"Rettungsring",9:"Reifen",10:"Werkstatt",11:"Paletten",12:"Tank",13:"Frachtbox",14:"Fischkiste",15:"Lotsenfeuer",16:"Strandhafer"})[-typ]);
    }
  }
  if(!og){
  if (n===hafen) {

    for (let i=0;i<4;i++) {
      const kai=gruppe();
      kai.rotation.y=pi*i/2;
      g.add(kai);
      const z=-a-3;
      // Die farbigen Tore stimmen mit den vier Fahrspuren und dem Lageplan überein.
      const marke=kai.children.length;
      const [nr,name,farbe]=bezirke[i];
      for(const d of [-1,1]) {
        box(kai,0x263e52,d*2.35,1.91,-a,.21,3.85,.21);
        box(kai,gold,d*2.35,.84,-a,.24,.83,.24);
        box(kai,0xffe8ab,d*2.35,4,-a,.35,.26,.35);
      }
      box(kai,0x244157,0,3.32,-a,4.9,1.16,.26);
      schild(kai,nr+"  "+name,farbe,0,3.32,-a+.14,4.7,1.04);
      merken(kai,marke,"Tor "+nr);
      const mast=kai.children.length;
      const mx=a-1.3;
      rund(kai,0x445468,mx,2.72,-a,.14,5.44,.14);
      box(kai,0x1c2e40,mx,5.23,-a,1.43,.87,.21);
      for(const u of [-1,0,1]) for(const v of [-1,1])
        box(kai,0xffedbf,mx+u*.43,5.23+v*.2,-a+.12,.33,.29,.07);
      for(let j=0;j<6;j++) box(kai,j%2?gold:dunkel,mx,.54+j*.2,-a,.23,.19,.23);
      merken(kai,mast,"Flutlicht");
      const leine=kai.children.length;
      const draht=t=>3.75+1.33*t-.76*Math.sin(Math.PI*t);
      for(let j=0;j<12;j++) {
        const dx=(mx-2.35)/12, dy=draht((j+1)/12)-draht(j/12);
        const x=2.35+dx*(j+.5), y=draht(j/12)+dy*.5;
        box(kai,dunkel,x,y,-a,Math.hypot(dx,dy)+.02,.04,.04,Math.atan2(dy,dx));
        if (j%2) kegel(kai,j%4===1?rot:weiss,x,y-.2,-a,.34,.43,.08,pi);
      }
      merken(kai,leine,"Wimpelkette");
      const anfang=kai.children.length;
      if (i===0) {
        // Portalkran mit Laufkatze, Seilen und schwebender Ladung.
        for (const x of [-5,1]) {
          box(kai,gold,x,3.5,z,.41,8.6,.55);
          box(kai,holz,x,3.3,z-.55,.22,8.4,.27,0,.14);
          box(kai,dunkel,x,1,z,.55,.65,.64);
        }
        box(kai,gold,-2,7.3,z,11,.54,.64);
        box(kai,gold,-2,8.31,z,11,.14,.52);
        for(let j=0;j<20;j++) box(kai,0xff922f,-7.17+j*.55,7.93,z,.086,1.03,.12,j%2 ? .54 : -.54);
        for (const x of [-5,1]) {
          for (let j=1;j<14;j++) box(kai,dunkel,x,j*.49,z+.31,.64,.054,.07);
          box(kai,0xff5342,x,8.56,z,.19,.28,.19);
        }
        box(kai,0x184259,1,6.44,z,1.39,1.2,1.35);
        box(kai,0x87eaff,1,6.62,z+.68,1.22,.58,.07);
        for (const x of [-2.8,-1.2]) box(kai,dunkel,x,5.65,z,.045,3,.045);
        box(kai,0xd85337,-2,3.74,z,2.6,1.1,1);
      } else if (i===1) {
        // Westkai mit Frachter und Brücke.
        box(kai,0x852d3d,0,.12,z,14,1.68,3);
        box(kai,dunkel,0,1.1,z,14.3,.65,3.2);
        for (let j=-2;j<=1;j++) for (let l=0;l<2;l++)
          box(kai,[0xe95f3b,0x159c9a,0xffb133,0x3f619e][j+2+l&3],j*2.63,2+l*1.25,z,2.56,1.21,2.1);
        box(kai,weiss,5,3.12,z,2.7,3.6,2.6);
        box(kai,0x165069,5,4.4,z,2.9,.59,2.77);
        box(kai,rot,5,5.68,z,.88,1.6,.9);
        for(let j=0;j<9;j++) rund(kai,0x9acede,4.16+j*.21,4.4,z+1.4,.12,.05,.12,0,pi/2);
        schild(kai,"ABAN",farbe,-2,.91,z+1.62,2.6,.72);
      } else if (i===2) {
        for (const x of [-4,0,4]) {
          rund(kai,weiss,x,2.25,z,3.6,6,3.6);
          rund(kai,0x2996b1,x,4,z,3.67,.66,3.67);
          kegel(kai,0x354763,x,5.84,z,3.8,1.25,3.8);
          box(kai,gold,x,2.6,z+1.8,.19,5.2,.17);
        }
      } else {
        for (let j=0;j<6;j++) rund(kai,j%2 ? rot : weiss,0,j*1.13,z,2.9-j*.19,1.15,2.9-j*.19);
        rund(kai,dunkel,0,6.36,z,2.6,.23,2.6);
        rund(kai,0xffdd73,0,7,z,1.73,1.3,1.73);
        kegel(kai,rot,0,8.2,z,2.57,1.2,2.57);
      }
      merken(kai,anfang,["Kran","Frachter","Silos","Leuchtturm"][i]);
      // Kleine Boote, Bojen und Wolken bleiben außerhalb der Laufwege.
      for (const d of [-1,1]) {
        const x=d*(a-3);
        rund(kai,rot,x,-.25,z,1.18,1.1,1.18);
        rund(kai,weiss,x,.31,z,.88,.32,.88);
        kegel(kai,rot,x,.88,z,.8,.83,.8);
        merken(kai,kai.children.length-3,"Boje");
        box(kai,weiss,x,.04,z-4,3.7,1.14,1.83);
        box(kai,0x186778,x,.38,z-4,3.8,.17,1.94);
        box(kai,holz,x,2.48,z-4,.09,4,.09);
        kegel(kai,d>0 ? weiss : gold,x+.41,2.63,z-4,2,3.5,.26,.24);
        merken(kai,kai.children.length-4,"Segelboot","Boot"+d);
        for(let j=-2;j<=2;j++) ball(kai,0xffedd9,x+j*1.41,8.4+d-j*j*.22,z-5,3.26,2-j*j*.28,1.55);
        merken(kai,kai.children.length-5,"Wolke");
      }
      for (let j=-a;j<=a;j+=3) {
        box(kai,dunkel,j,.59,-a,.28,.56,.28);
        box(kai,gold,j,.9,-a,.36,.12,.36);
        merken(kai,kai.children.length-2,"Poller");
        box(kai,0x74e6eb,j,-.75,z-2+Math.sin(j)*1.8,1.8,.03,.14);
      }
      kai.traverse(o => { if (o.isMesh) o.userData.ufer=i; });
    }
  } else if(hotel){
    // Die Fassaden gehören zum jeweiligen Stockwerk.
  } else if (frei) {
    kulisse(g,n,a,merken,werkzeug);
  } else for (let i = -5; i <= 5; i++) {
    const ab=g.children.length;
    const x = i * 2.82,
      z = -a - 2.28 - (i % 2),
      h = 2.89 + Math.sin(i * 7 + n) * 1.82;
    box(g, i % 2 ? rand : akzent, x, h / 2, z, 2.62, h, 2);
    for (let k = 0; k < h - 0.56; k++)
      for (let j = -1; j <= 1; j++)
        box(g, n === 4 ? gold : weiss, x + j * 0.706, k + 0.43, z + 1.018, 0.381, 0.446, 0.041);
    if (n === 0 || n === 6 || n === 4) kegel(g, holz, x, h + 0.41, z, 3.56, 1.33, 3.55);
    merken(g,ab,"Haus","Haus"+i);
  }
  if (n === 0 && !haus) {
    for (const x of [-6, -3])
      for (const z of [-6, -3]) {
        rund(g, 0xf2ae50, x, 0.008, z, 1.84, 0.012, 1.84);
        rund(g, 0x18bfc0, x, 0.016, z, 1.68, 0.01, 1.68);
        merken(g,g.children.length-2,"Wasserbecken");
      }
  }
  if (n === 4 && !hotel) {
    for (let i = 1 - a; i < a; i++)
      for (const x of [-0.39, 0.39]) {
        box(g, gold, x, 0.007, i, 0.032, 0.013, 1);
        box(g, gold, i, 0.007, x, 1, 0.013, 0.032);
      }
  }
  if (n === 1 || n === 3) {
    for (let x = 1 - a; x < a; x++) {
      box(g, x % 2 ? weiss : akzent, x, 1.21, -a + 0.75, 1, 0.127, 1.1, 0, 0.19);
      merken(g,g.children.length-1,"Markise","Markise"+(x%2 ? 1 : 0));
    }
  }
  if (n === 6) {
    for (const x of [-1, 1])
      for (const z of [-1, 1]) {
        if (platz&&!stadt) {
          rund(g, 0xe6cab1, x * 3, 0.11, z * 3, 1.22, 0.22, 1.22);
          rund(g, 0x6bdbfc, x * 3, 0.23, z * 3, 0.99, 0.04, 0.99);
          ball(g, 0x8ff9ff, x * 3, 0.41, z * 3, 0.244, 0.64, 0.244);
        }
        for (let i = 0; i < 8; i++) {
          const blume = x * (0.64 + i * 0.91);
          ball(g, i % 2 ? weiss : gold, blume, 0.053, z * (a - 0.57), 0.137, 0.14, 0.135);
          merken(g,g.children.length-1,"Blüte","Blüte"+i%2);
        }
      }
  }
  if (n === 2) {
    for (const x of [-5, 5]) {
      const flug = gruppe();
      flug.position.set(x, 1.2, -a - 0.5);
      flug.rotation.y = x * 0.17;
      ball(flug, weiss, 0, 0.45, 0, 0.81, 0.77, 4.5);
      box(flug, 0xed7441, 0, 0.5, 0, 4.88, 0.116, 0.834);
      ball(flug, 0x1f4066, 0, 0.61, 1.6, 0.555, 0.42, 0.84);
      box(flug, 0xe54634, 0, 0.98, -1.7, 0.152, 1.13, 0.52);
      for (const i of [-1, 1]) rund(flug, 0x233446, i * 1.264, 0.282, 0.148, 0.46, 0.86, 0.461, 0, pi / 2);
      flug.traverse(o=>{if(o.isMesh)o.userData.ufer=0});
      g.add(flug);
      merken(g,g.children.length-1,"Flugzeug","Flugzeug"+x);
    }

  }
  if (n === 5) {
    for (let i = 0; i < 21; i++) {
      const x = (i - 10) * 0.74;
      kegel(
        g,
        [gold, 0xfa5861, 0x42bdbc][i % 3],
        x,
        1.87 + Math.cos(x) * 0.348,
        -a + 0.73,
        0.42,
        0.63,
        0.42,
        pi,
      );
      merken(g,g.children.length-1,"Wimpel","Wimpel"+i%3);
    }
    const ab=g.children.length;
    ring(g, rot, 1, 3.4, -radius, 7, 7, 0.54);
    for (let i = 0; i < 12; i++) {
      const a = (i * pi) / 6;
      box(g, gold, 1, 3.4, -radius, 0.075, 5.67, 0.08, a);
      ball(
        g,
        i % 2 ? 0x35e6ed : gold,
        1 + 2.7 * Math.sin(a),
        3.4 + 2.7 * Math.cos(a),
        -radius + 0.12,
        0.67,
        0.69,
        0.69,
      );
    }
    merken(g,ab,"Riesenrad");
    for(let i=ab;i<g.children.length;i++)g.children[i].userData.ufer=0;
  }
  for (const { x, z } of garten) {
    if (Math.abs(z) >= a) continue;
    rund(g, dunkel, x, 0.013, z, 0.99, 0.024, 0.99);
    ring(g, 0x55fafa, x, 0.048, z, 1, 1, 0.24, 0, pi / 2);
    merken(g,g.children.length-2,"Schacht");
    g.children.at(-1).userData.ufer=5;
    g.children.at(-2).userData.ufer=5;
  }
  }
  if(stadt){
    const ab=g.children.length;
    bauen(g,werkzeug,schild);
    for(const teil of g.children.slice(ab)){
      const {x,z,y}=teil.position;
      if(y>.27)teil.userData.ort={x,z};
    }
  }
  else if (platz) {
    if (!haus)
      for (const x of [-1, 1]) {
        rund(g, akzent, x, 0.065, 0, 0.8, 0.13, 0.8);
        kegel(g, gold, x, 0.342, 0, 0.49, 0.49, 0.49);
      }
    if (haus) {
      einrichten(g,werkzeug,haus);
      for (let i = -2; i <= 2; i++) box(g, teppich, i, 0.019, 0, 0.998, 0.03, 3);
      ring(g, gold, 0, 0.04, 0, 2.1, 2.1, 0.068, 0, pi / 2);
    }
  }
  // Kleine Details zwischen den großen Requisiten.
  for (let i = 0; i < (hotel||og||stadt||haus?0:125); i++) {
    const x = (Math.sin(i * 85.17) * 0.48 + Math.cos(i * 3.21) * 0.5) * (a - 1),
      z = Math.sin(i * 11.63) * (a - 1);
    const ab=g.children.length;
    if (n === 6 || n === 11) {
      for (let j = -1; j <= 1; j++)
        kegel(g, j === 1 ? 0x82c94f : 0x419861, x + j * 0.07, 0.074, z, 0.065, 0.18, 0.062, -j * 0.47);
      ball(g, i % 2 ? 0xff99c1 : weiss, x, 0.16, z, 0.092, 0.087, 0.104);
    } else if (n === 7 || n === 8 || n === 9) {
      ball(g, n === 7 ? weiss : n === 9 ? 0xffedb5 : 0x885045, x, 0.021, z, 0.156, 0.114, 0.142);
    } else if (i % 3 === 0) box(g, akzent, x, 0.013, z, 0.08, 0.018, 0.08, 0, 0).rotation.y = 0.78;
    if (n===6 || n===11) merken(g,ab,"Blume","Blume"+i%2);
    if ([7,8,9].includes(n)) merken(g,ab,"Stein");
  }
  const inselGruppe = bündeln(g);
  // Die originalen Weltmatrizen stehen nach dem Bündeln fest.
  inselGruppe.userData.masken = abschliessen();
  inselGruppe.userData.belag=belag.bauen(plan);
  if(haus)parkett(inselGruppe.userData.belag.material.map,haus,a);
  inselGruppe.add(inselGruppe.userData.belag);
  return inselGruppe;
}
function schiebetueren(sz,feld,n,klang){
  const rahmen=gruppe();

  const tore=feld.tore;
  for(const q of tore){
    const g=gruppe(),w=q.breite;
    rahmen.add(g);
    g.position.set(q.x,0,q.z);
    g.rotation.y=q.quer?0:pi/2;
    const lift=q===tore[0];
    const stil=n===4?null:stockdaten(n,feld.og);
    const farbe=lift?(stil?.wand??0xbb7029):(stil?.wand??welten[n][2]),kante=lift?gold:(stil?.akzent??welten[n][4]);
    if(lift){
      box(g,dunkel,0,2.31,0,.85,.44,.19);
      q.pfeile=[];
      for(const d of [-1,1]){
        box(g,gold,d*w/2,1,0,.09,2,.31);
        q.pfeile.push(box(g,0xffe388,d*.088,2.31,0,.29,.08,.23));
      }
      box(g,0xffc73e,0,.038,0,w,.018,1.16);
    }
    box(g,dunkel,0,1.97,0,w+.16,.17,.26);
    box(g,kante,0,2.08,0,w+.21,.07,.28);
    box(g,dunkel,0,.028,0,w,.045,.27);
    q.licht=box(g,0x8df9db,0,1.97,0,.41,.055,.28);
    q.fluegel=[];
    for(const d of [-1,1]){
      const blatt=gruppe();
      g.add(blatt);
      q.fluegel.push(blatt);
      const u=-d*w/4;
      box(blatt,farbe,u,.97,0,w/2,1.86,.094);
      box(blatt,dunkel,u,1.32,0,w*.37,.66,.112);
      box(blatt,0x70b7bf,u,1.32,0,w*.32,.57,.127);
      box(blatt,0xd3f7ee,u,1.49,0,w*.27,.055,.136);
      box(blatt,kante,u,.29,0,w*.48,.13,.135);
      box(blatt,gold,-d*(w*.5-.06),.86,0,.055,.3,.16);
      blatt.position.x=d*w/2;
    }
    q.auf=0;
  }
  // Alle beweglichen Paneele in einem Zeichenaufruf zusammenfassen.
  const teile=[];
  rahmen.traverse(o=>{if(o.isMesh)teile.push(o)});
  const material=lack();
  const mesh=new T.InstancedMesh(formen[0],material,teile.length);
  mesh.frustumCulled=false;
  mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
  if(teile.length)mesh.setColorAt(0,teile[0].material.color);
  sz.add(mesh);
  let etage;
  function bewegen(s,p,og,dt,wartet){
    let neu=etage!==og;
    etage=og;

    for(const q of tore){
      const {x,z}=q;
      if(q.pfeile)for(const o of q.pfeile)o.rotation.z=-Math.sign(o.position.x)*(og===1?-1:1)*.7;
      const nah=o=>Math.abs(o.x-x)<(q.quer?q.breite/2+.5:1.85)&&
        Math.abs(o.z-z)<(q.quer?1.85:q.breite/2+.5);
      const offen=nah(p)||(!wartet && s.spieler.some(o=>o.dabei&&!o.aus&&!o.schutz&&o.og===og&&nah(o)));
      if(offen && !q.auf && !wartet && Math.hypot(p.x-x,p.z-z)<4)klang?.("tuer",{x,z});
      const vorher=q.auf;
      q.auf=Math.min(1,Math.max(0,q.auf+dt*(offen?6:-2)));
      if(vorher!==q.auf)neu=true;
      q.licht.scale.x=.41+q.auf*.44;
      for(const blatt of q.fluegel){
        blatt.visible=q.auf<1;
        blatt.scale.x=1-q.auf;
      }
    }
    if(!neu)return;
    rahmen.updateMatrixWorld(true);
    mesh.count=0;
    for(const o of teile){
      if(!o.parent.visible)continue;
      mesh.setMatrixAt(mesh.count,o.matrixWorld);
      mesh.setColorAt(mesh.count++,o.material.color);
    }
    mesh.instanceMatrix.needsUpdate=true;
    if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;
  }
  return {bewegen,entfernen(){sz.remove(mesh);mesh.dispose();material.dispose();}};
}
import {kulisse as stadtleben} from "./lichtfest.mjs?v=5c4202607626";
export function grafik(canvas,klang, eingebettet=false) {
  let innerWidth,innerHeight;
  let tueren;
  const r = new T.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: "high-performance" }),
    sz = new T.Scene(),
    cam = new T.PerspectiveCamera(40, 1, 0.22, 70);
  const sonne = new T.DirectionalLight(0xffedcf, 0.56);
  sonne.position.set(-16, 32, 13);
  r.shadowMap.enabled = !mobil&&!eingebettet;
  r.shadowMap.type = T.PCFSoftShadowMap;
  sonne.castShadow = !mobil;
  sonne.shadow.mapSize.set(1024,1024);
  Object.assign(sonne.shadow.camera, {left:-23,right:23,top:23,bottom:-23,near:1,far:80});
  sonne.shadow.camera.updateProjectionMatrix();
  sonne.shadow.normalBias = .025;
  sonne.shadow.bias = -.00035;
  const saum = new T.DirectionalLight(0xc2eaff, .26);
  saum.position.set(3, 2, -5);
  const licht=new T.HemisphereLight(0xfff6ff,0xbd9cdc,.62);
  let leben;
  sz.add(sonne,saum,licht);
  let welt,
    key,
    zoom = 2,
    stufe = 1,
    schnell = 0,
    letzte = 0,
    langsam = 0;
  function format() {
    innerWidth=Math.max(1,eingebettet?canvas.clientWidth:window.innerWidth);
    innerHeight=Math.max(1,eingebettet?canvas.clientHeight:window.innerHeight);
    cam.aspect = innerWidth / innerHeight;
    cam.updateProjectionMatrix();
    r.setPixelRatio(Math.min(zoom, devicePixelRatio, Math.sqrt(2800000 / (innerWidth * innerHeight))));
    r.setSize(innerWidth, innerHeight, false);
  }
  if(!eingebettet)addEventListener("resize",format);
  format();
  const ausschnitt = new T.Frustum(),
    matrix = new T.Matrix4();
  const figuren = new Map(),
    ziel = new T.Vector3(),
    focus = new T.Vector3(),
    effekte = new Map();
  const halo = new T.Mesh(
    new T.RingGeometry(0.49, 0.553, 36),
    new T.MeshBasicMaterial({ color: 0xffffff, side: T.DoubleSide }),
  );
  halo.rotation.x = -pi / 2;
  // Vier Kompassbögen um die eigene Figur. Bei einem Scan wird der Kreis weiter.
  const kompassGeo = new T.RingGeometry(.62,.674,48);
  const segmente=[];
  for(let j=0;j<48;j++)if(j%12<7){
    const v=j+49;segmente.push(j,j+1,v+1,j,v+1,v);
  }
  kompassGeo.setIndex(segmente);
  const kompass=new T.Mesh(kompassGeo,new T.MeshBasicMaterial({color:0xfff0b3,side:T.DoubleSide}));
  halo.add(kompass);
  const kontur = new T.Mesh(new T.RingGeometry(.55,.592,36),
    new T.MeshBasicMaterial({color:0x502542, side:T.DoubleSide}));
  kontur.rotation.x = -pi / 2;
  // Die Markierung gehört nur zur eigenen Figur, auch hinter hohen Requisiten.
  const pfeil = document.createElement("canvas");
  pfeil.width = pfeil.height = 64;
  const stift = pfeil.getContext("2d");
  stift.beginPath();
  stift.moveTo(7, 13);
  stift.lineTo(57, 13);
  stift.lineTo(32, 51);
  stift.closePath();
  stift.lineJoin = "round";
  stift.lineWidth = 8;
  stift.strokeStyle = "#41203d";
  stift.stroke();
  stift.fillStyle = "#ffe54c";
  stift.fill();
  const zeiger = new T.Sprite(new T.SpriteMaterial({
    map: new T.CanvasTexture(pfeil), depthWrite:false, depthTest:false, fog:false,
  }));
  zeiger.renderOrder = 20;
  sz.add(halo, kontur, zeiger);
  const muenzen = new T.InstancedMesh(
    formen[1],
    new T.MeshLambertMaterial({ color: 0xffca21, emissive: 0x9b4710 }),
    100,
  );
  const konfetti = new T.InstancedMesh(new T.BoxGeometry(), new T.MeshBasicMaterial(), 256);
  for (let i = 0; i < 256; i++)
    konfetti.setColorAt(i, new T.Color([0xffc431, 0xff6265, 0x4cfbdc, 0xffffff, 0xfd8fcd][i % 5]));
  muenzen.frustumCulled = konfetti.frustumCulled = false;
  sz.add(muenzen, konfetti);
  const hilfe=new T.InstancedMesh(new T.CylinderGeometry(.10,.12,.028,8),
    new T.MeshBasicMaterial({color:0x59ffe0}),36);
  hilfe.frustumCulled=false;
  hilfe.count=0;
  sz.add(hilfe);
  function zeichneSpur(p,weg){
    hilfe.count=0;
    if(!weg?.length)return;
    let x=p.x,z=p.z;
    for(const q of weg){
      const dx=q.x-x,dz=q.z-z;
      const anzahl=Math.ceil(Math.hypot(dx,dz)*2);
      for(let i=1;i<=anzahl && hilfe.count<36;i++){
        const a=x+dx*i/anzahl,b=z+dz*i/anzahl;
        if(Math.hypot(p.x-a,p.z-b)<.65)continue;
        const h=!eingebettet&&lauf(a,b)?geschosshoehe*(treppenstand({x:a,z:b})-p.og)+.19:.07;
        hilfe.setMatrixAt(hilfe.count++,tmp.matrix.makeTranslation(a,h,b));
      }
      x=q.x;z=q.z;
    }
    hilfe.instanceMatrix.needsUpdate=true;
  }
  const tmp = new T.Object3D(), extras = baueEffekte(sz);
  const ruhig = matchMedia("(prefers-reduced-motion: reduce)");
  function partikel(s, t, ich, sichtbar) {
    muenzen.count = 0;
    konfetti.count = 0;
    if (s.phase === "jagd")
      for (const m of s.geld || []) {
        if ((m.og||0)!==(ich.og||0) || m.weg || Math.abs(m.x - ich.x) > 14 || Math.abs(m.z - ich.z) > 12) continue;
        tmp.position.set(m.x, 0.45 + 0.096 * Math.sin(4 * t + m.z), m.z);
        tmp.scale.set(0.41, 0.116, 0.41);
        tmp.rotation.set(pi / 2 + 0.43, 0, t * 2 + m.x);
        tmp.updateMatrix();
        muenzen.setMatrixAt(muenzen.count++, tmp.matrix);
      }
    muenzen.instanceMatrix.needsUpdate = true;
    for (const e of sichtbar) {
      if (!["schatz", "serie", "gefangen", "treffer", "wechsel", "reingelegt", "gold", "mut", "tunnel", "kopie", "tanz"].includes(e.a))
        continue;
      const u = 1 - Math.min(1, e.t);
      for (let i = 0; i < (ruhig.matches ? 0 : 19) && konfetti.count < 256; i++) {
        const a = i * 2.4,
          r = (0.13 + u) * (0.47 + (i % 5) * 0.27);
        tmp.position.set(
          e.x + Math.cos(a) * r,
          0.17 + (1 - u) * (0.55 + u * (4 + (i % 8))),
          e.z + Math.sin(a) * r,
        );
        tmp.scale.set(0.079 * (1 - u), 0.14 * (1 - u), 0.036);
        tmp.rotation.set(a + t * 3, a, t * 6);
        tmp.updateMatrix();
        konfetti.setMatrixAt(konfetti.count++, tmp.matrix);
      }
    }
    konfetti.instanceMatrix.needsUpdate = true;
  }
  let stockwerke=[],aktuell;
  let umgebung, sperren, hoehe = 0, meer, himmel, vorlauf=0;
  const strahl = new T.Raycaster();
  function zeichnen(s, id, t, menue, info, sicht = 0, blick = 0, neigung = .43,abstand3D=1,leitweg) {
    if(eingebettet&&(innerWidth!==canvas.clientWidth||innerHeight!==canvas.clientHeight))format();
    const dt = Math.min(.1, Math.max(.001, t - letzte));
    langsam = dt > .032 ? langsam + 1 : Math.max(0, langsam - 1);
    schnell = dt < .021 ? schnell + 1 : 0;
    if (langsam > 40 && Math.min(zoom,devicePixelRatio) > 1) {
      zoom = Math.max(1, Math.min(devicePixelRatio,zoom) - .25);
      format();
      langsam = 0;
    } else if (langsam > 40 && r.shadowMap.enabled) {
      // Auf schwachen Geräten bleiben die weichen Kontaktschatten erhalten.
      r.shadowMap.enabled = false;
      sonne.castShadow = false;
      langsam = 0;
    } else if (schnell > 240 && zoom < Math.min(devicePixelRatio,2)) {
      zoom = Math.min(zoom+.25,devicePixelRatio,2);
      format();
      schnell = 0;
    }
    letzte = t;
    const ich = s.spieler.find((p) => p.id === id) || s.spieler[0];
    if (!ich) return;
    const sucher = s.spieler.find((p) => p.id === s.sucher),
      wartet = ich === sucher && s.phase === "verstecken";
    const radius = s.phase === "platz" ? randfeld : s.radius || randfeld,
      n = s.haus ? 0 : s.welt,
      planNr=s.haus ? (s.haus.plan===1?-2:-1) : s.phase==="platz" ? 0 : s.planNr || 0,
      k = planNr + "/" + radius + "-" + n + "-" + menue + "-" + s.phase.startsWith("platz") + "-" + (s.haus?.stil ?? "frei")+"-"+(s.haus?.deko||0);
    if (k !== key) {
      if(welt)sz.remove(welt);
      for(const alt of stockwerke){
        for (const o of alt.children) {
          if (o.isInstancedMesh) o.dispose();
          else {
            o.geometry.dispose();
            o.material.map.dispose();
          }
          if (o.material !== weich) o.material.dispose();
        }
      }
      leben?.entfernen();
      leben=!menue&&s.phase==="platz"&&!s.haus&&n===6?stadtleben(T,sz,sonne,saum,licht):null;
      key = k;
      const spiel=!menue && s.phase!=="platz" && !s.haus;
      sperren=karte(n,radius,!spiel,planNr);
      aktuell=-1;
      himmel?.entfernen();
      umgebung?.entfernen();
      umgebung=spiel ? umfeld(sz,n,radius,sperren.teile) : null;
      himmel=spiel && n!==hafen ? panorama(sz,n) : null;
      hoehe=neigung;
      vorlauf=0;
      if (n===hafen && !meer) meer=kueste(sz);
      sonne.position.set(n===hafen ? 17 : -16,32,n===hafen ? -24 : 13);
      sonne.color.set(n===hafen ? 0xffd6a8 : nacht(n) ? 0xa7c8ff : 0xffedcf);
      const plaene=sperren.keller?[sperren,sperren.oben,sperren.keller]:[sperren];
      const nummern=new Map();
      stockwerke=plaene.map((f,i)=>insel(n,s.phase==="platz",s.haus,menue,radius,f.teile,i,nummern));
      zeichnen.masken=new Map();
      for(const stock of stockwerke)for(const [nummer,maske] of stock.userData.masken)
        if(!zeichnen.masken.has(nummer))zeichnen.masken.set(nummer,maske);
      const extras = [new T.Mesh(formen[1],muenzen.material),ding(21),ding(22),ding(20)];
      extras[0].scale.set(.41,.116,.41);
      extras[0].rotation.x=pi/2+.43;
      extras[0].position.y=.45;
      extras[2].position.y=.12;
      extras.forEach((modell,i)=>zeichnen.masken.set(1000+i,{modell,name:["Münze","Banane","Torte","Ente"][i]}));
      sz.background = new T.Color(welten[n][1]);
      sz.fog = new T.Fog(himmel ? reise[n].farben[2] : welten[n][1], 15, 30);
      sonne.intensity = n===hafen ? .69 : n === 4 ? 0.36 : 0.48;
      focus.set(ich.x, 0, ich.z);
    }
    leben?.zeichnen(s,t,ruhig.matches);
    const folgt = ich.aus ? sucher || ich : ich;
    const og=folgt.og||0;
    const index=sperren.keller?og:0;
    if(aktuell!==index){
      if(welt)sz.remove(welt);
      aktuell=index;
      welt=stockwerke[index];
      sz.add(welt);
      tueren?.entfernen();
      tueren=sperren.oben?schiebetueren(sz,index?ebene(sperren,folgt):sperren,n,klang):null;
      if(sperren.keller && n!==4){
        const f=stockdaten(n,og);
        sonne.color.set(og===2?f.akzent:og===1?0xffeddb:nacht(n)?0xc3c4ff:0xffdfac);
        sonne.intensity=og===2?.6:og===1?.7:.55;
        sz.fog.color.set(og?f.wand:!himmel?welten[n][1]:reise[n].farben[2]);
        if(!leben)sz.background.set(og===2?0x142235:welten[n][1]);
        focus.set(folgt.x,0,folgt.z);
      }else if(sperren.keller){
        sonne.color.set([0xffd0a7,0xb8e6ff,0xa8d6dd][og]);
        sonne.intensity=[.54,.61,.4][og];
        sz.fog.color.set([0x623b59,0x527ab5,0x1c2b33][og]);
        focus.set(folgt.x,0,folgt.z);
      }
    }
    const aufgang=lauf(folgt.x,folgt.z);
    const hub=aufgang && sperren.oben ? geschosshoehe*(treppenstand(folgt)-og) : 0;

    tueren?.bewegen(s,folgt,og,dt,wartet);
    const boden=welt.userData.belag;
    if(boden.userData.zeit)boden.userData.zeit.value=ruhig.matches?0:t;
    ziel.set(folgt.x, 0, folgt.z);
    if(leben){
      // Zum Rand hin die Kamera sanft nach innen führen.
      const ruecken=(v,ab)=>Math.sign(v)*Math.max(0,Math.abs(v)-ab);
      ziel.x-=ruecken(ziel.x,6)*.22;
      ziel.z-=ruecken(ziel.z,5)*.31;
    }
    if (focus.distanceToSquared(ziel) > 9) focus.copy(ziel);
    else focus.lerp(ziel, 1 - Math.exp(-dt * 18));
    const nah = !menue && sicht===3;
    const fov = nah ? (cam.aspect<1 ? 76 : 61) : 40;
    if (cam.fov!==fov) {
      cam.fov=fov;
      cam.updateProjectionMatrix();
    }
    if (nah) {
      const x=Math.sin(blick), z=Math.cos(blick);
      // Die Hand bestimmt die Neigung. Im Sprint öffnet sich der Bildausschnitt.
      // Beim Abstieg muss der Blick steiler sein als der Treppenlauf.
      const d=Math.sign(folgt.x),tiefe=d*folgt.z;
      const randabstand=Math.max(Math.abs(Math.abs(folgt.x)-6.5)-1,1.5-tiefe,tiefe-5.5);
      const naehe=sperren.oben?Math.max(0,Math.min(1,1-randabstand/2)):0;
      const winkel=neigung+naehe*Math.max(0,.4+.56*Math.max(0,d*z)-neigung,.82-neigung);
      hoehe+=(winkel-hoehe)*(ruhig.matches || dt===0 ? 1 : 1-Math.exp(-dt*16));
      vorlauf+=((folgt.boost && !ruhig.matches ? .54 : 0)-vorlauf)*(1-Math.exp(-dt*5));
      const abstand=(s.phase==="platz"&&!s.haus ? (Math.max(8,Math.min(19.5,8.75/cam.aspect))) : cam.aspect<1 ? 7.45 : 6.55)*abstand3D+vorlauf;
      const neig=Math.max(hoehe,winkel);
      const l=abstand*Math.cos(neig);
      cam.position.set(focus.x+x*l, .85+Math.sin(neig)*abstand, focus.z+z*l);
      cam.lookAt(focus.x-x*1.15,1.05,focus.z-z*1.15);
      sz.fog.near=s.phase==="platz"?20:13;
      sz.fog.far=36;
    } else if (menue) {
      sz.fog.near = 9;
      sz.fog.far = 20;
      cam.position.set(2.21 + Math.sin(t * 0.3) * 0.6, 3.4, 5.11);
      cam.lookAt(0, cam.aspect > 1 ? 0.7 : 1.08, 0);
    } else {
      // Mindestbreite im Hochformat, Mindesttiefe im Querformat.
      const faktor = [1, 1.33, .76][sicht];
      stufe += (faktor - stufe) * (ruhig.matches ? 1 : 1 - Math.exp(-dt * 10));
      const d = Math.max(eingebettet?11.5:9.4, (leben ? (eingebettet?9.6:10.7) : 7.6) / Math.max(.4, cam.aspect)) * stufe / (2 * Math.tan(pi/9));
      const winkel = (30 - (stufe - 1) * 22) * pi / 180;
      const z = focus.z + (cam.aspect < 1 ? .038 : .018) * d;
      cam.position.set(focus.x, d * Math.cos(winkel), z + d * Math.sin(winkel));
      cam.lookAt(focus.x, 0, z);
      sz.fog.near = d * 1.16;
      sz.fog.far = d * 1.85;
    }
    cam.position.y+=hub;
    const lokal=o=>({x:o.x,y:o.y-hub,z:o.z});
    freistellen(welt,{position:lokal(cam.position)},lokal(focus),dt,!menue,ruhig);
    himmel?.folgen(cam,og!==2);
    meer?.(n===hafen,cam,ruhig.matches ? 0 : t);
    cam.updateMatrixWorld();
    welt.updateMatrix();
    ausschnitt.setFromProjectionMatrix(matrix.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).multiply(welt.matrix));
    // Die Kulisse der Kameraseite darf den Blick über die Kaimauer nicht versperren.
    const rand=radius-.55;
    const pos=lokal(cam.position);
    const verdeckt=[pos.z < -rand,pos.x < -rand,pos.z > rand,pos.x > rand,false,!!og,!og];
    umgebung?.zeichnen(verdeckt,welt.rotation.y,ruhig.matches?0:t,canvas.height*cam.projectionMatrix.elements[5]*.5,og);
    for (const o of welt.children)
      o.visible = !verdeckt[o.userData.ufer] && ausschnitt.intersectsBox(o.userData.grenzen);
    const aktiv = new Set();
    const requisiten = s.phase === "jagd" || s.phase === "verstecken" ? [...(s.schalen || [])] : [];
    if (s.torte) requisiten.push(s.torte);
    if(s.phase==="jagd") s.schaetze?.forEach((m,i)=>{
      if(!m.weg) requisiten.push({...m,id:"schatz"+i,form:108,dabei:true});
    });
    for (const p of [...s.spieler, ...(s.kopien || []), ...requisiten]) {
      if(!gleich(p,folgt))continue;
      const erfasst=ich.scan && p!==ich && (!s.scanRadius || Math.hypot(ich.x-p.x,ich.z-p.z)<=s.scanRadius);
      if (!p.dabei || p.aus || (wartet && p !== ich) || (p.schutz && p !== ich && !erfasst)) continue;
      aktiv.add(p.id);
      let o = figuren.get(p.id);
      const form=p.ente ? 20 : p.form;
      const stil={...p.stil,tier:s.phase==="platz"?p.stil?.tier:0};
      const code = [k, form, p.farbe, p.hut,stil.haut,stil.brille,stil.tier,stil.schuh].join();
      if (o?.name !== code) {
        if (o) sz.remove(o);
        const vorlage = form>=23 && (form<100||form>108) && zeichnen.masken.get(form);
        o = vorlage ? gruppe() : ding(form, farben[p.farbe], p.hut,stil);
        if (vorlage) o.add(vorlage.modell.clone());
        o.name = code;
        figuren.set(p.id, o);
        sz.add(o);
        o.position.set(p.x, 0, p.z);
      }
      const laeuft = Math.hypot(o.position.x - p.x, o.position.z - p.z) > 0.026;
      if (Math.abs(o.position.x - p.x) + Math.abs(o.position.z - p.z) > 3) o.position.set(p.x, 0, p.z);
      const nachlauf=1-Math.exp(-dt*28);
      const nx=o.position.x+(p.x-o.position.x)*nachlauf,nz=o.position.z+(p.z-o.position.z)*nachlauf;
      if(ebene(sperren,folgt).frei(nx,nz)){o.position.x=nx;o.position.z=nz;}
      else {o.position.x=p.x;o.position.z=p.z;}
      o.position.y = p.tanz
        ? 0.29 * Math.abs(Math.sin(t * 8))
        : laeuft
          ? 0.086 * Math.abs(Math.sin(t * 12))
          : 0;
      if (s.einsatz > 0 && (n === 5 || n === 8))
        o.position.y += Math.abs(Math.sin(t * (n === 5 ? 6 : 2.5) + p.z * 0.25)) * (n === 5 ? 0.44 : 1.25);
      if (!p.form) {
        const beat = Math.sin(t * (p.tanz ? 16 : 11)),
          lauf = laeuft || p.tanz ? beat : 0;
        for (const glied of o.children) {
          if(glied.name==="tier")glied.position.y=.06*Math.abs(Math.sin(t*(laeuft?11:3)));
          const seite = Math.sign(glied.position.x);
          if (glied.name === "schuh" || glied.name === "sohle")
            glied.position.z = (glied.name === "schuh" ? 0.047 : 0.071) + seite * lauf * 0.146;
          if (glied.name === "arm" || glied.name === "hand") {
            const hand = glied.name === "hand";
            glied.position.z = (hand ? 0.045 : 0) - seite * lauf * (hand ? 0.16 : 0.09);
            glied.position.y =
              (hand ? 0.23 : 0.37) +
              (p.tanz || (menue && seite < 0) ? (0.5 + 0.047 * Math.sin(t * 8)) * (hand ? 1 : 0.51) : 0);
          }
        }
      }
      o.rotation.y = p.schreck ? t * 14 : p.tanz ? t * 7 : p.form ? (p.drehung||0)*pi/2 : p.w;
      if (nah && p===ich && !form && !p.schreck && !p.tanz) o.rotation.y=blick+pi;
      o.rotation.z = laeuft ? 0.085 * Math.sin(t * 12) : menue ? 0.067 * Math.sin(t * 3) : 0;
      o.scale.setScalar(menue ? 1.13 : p.schutz ? 0.68 : form && form<109 ? 1 : .94);
      if(leben&&p.pose){
        const {i,rest}=p.pose;
        if(i===4)o.position.set(-3.47,3.1,5.4);
        if(i===0)o.position.set(-5.24,.34,8.3);
        if(i===3){o.rotation.x=-1.32;o.position.set(-9.1,.36,5.06)}
        if(i===2)o.position.y=.18+1.9*4*((rest/.8)%1)*(1-(rest/.8)%1);
        if(i===1)o.position.y=.42*Math.sin(Math.min(1,(1.6-rest)/.52)*pi);
        if(i===0||i===4)for(const glied of o.children){
          if(glied.name==="schuh"||glied.name==="sohle")glied.position.z+=.25;
        }
      }
      if (form === 20) {
        const trab=Math.sin(t*17), flattern=Math.cos(t*23);
        o.rotation.y=p.schreck ? t*10 : p.w;
        o.rotation.z=trab*(laeuft ? .24 : .08);
        o.position.y+=.1*Math.abs(trab);
        o.scale.setScalar(p.von ? .91 : 1.16);
        for (const teil of o.children) {
          const i=Math.sign(teil.position.x);
          if (teil.name==="fluegel") teil.rotation.z=i*(.45+.48*flattern);
          if (teil.name==="fuss") teil.position.z=.09+i*trab*.17;
          if (teil.name==="schnabel") teil.position.y=.8+.046*flattern;
        }
      }
      if(p.flug){
        const a=p.flug.t;
        o.position.y=4*a*(1-a)*(p.flug.ziel?1.37:.82);
        o.rotation.z+=.18*Math.sin(a*2*pi);
      }
      if (form===1000) {
        o.children[0].rotation.z=t*2+p.x;
        o.children[0].position.y=.45+.096*Math.sin(4*t+p.z);
      }
      if (form===21) o.scale.setScalar(1+Math.sin(t*7)*.075);
      if (form===22) {
        o.position.set(p.x,.61+Math.sin(pi*p.t/.85)*.72,p.z);
        o.rotation.set(t*8,p.w,t*5);
      }
      if (p.rutsch) {
        o.rotation.z=.82*Math.sin(t*12);
        o.position.y=.34+Math.sin(t*15)*.14;
      }
      const h=sperren.oben && lauf(p.x,p.z) ? geschosshoehe*(treppenstand(p)-og)+.11 : 0;
      o.position.y+=h;
      if (p === ich) halo.position.set(o.position.x, h+.058, o.position.z);
      if (form!==108 && form!==21 && form!==22 && !menue && (s.phase === "platz" || p.tanz || erfasst)) {
        const v = ziel.set(p.x, h+1.62, p.z).project(cam);
        const x = ((v.x + 1) * innerWidth) / 2,
          y = ((1 - v.y) * innerHeight) / 2;
        if (erfasst)
          info(
            p,
            Math.min(innerWidth - 25, Math.max(25, x)),
            Math.min(innerHeight - 176, Math.max(108, y)),
            Math.ceil(Math.hypot(ich.x - p.x, ich.z - p.z)),
          );
        else if (v.z<1 && v.z>-1 && x > 0 && x < innerWidth) info(p, x, y);
      }
    }
    halo.visible = !menue && !ich.aus;
    kompass.rotation.z=ruhig.matches?0:t*(ich.boost?2:.48);
    kompass.material.color.set(ich.scan?0xff9168:ich.boost?0x69faff:0xffefac);
    kompass.scale.setScalar(ich.scan&&!ruhig.matches?1.12+.08*Math.sin(t*7):1);
    kontur.visible = halo.visible;
    kontur.position.copy(halo.position);
    zeiger.visible = halo.visible && s.phase !== "platz" && !ich.tanz;
    if (zeiger.visible) {
      zeiger.position.copy(halo.position);
      zeiger.position.y += nah ? 1.66 : 1.95;
      const groesse = cam.position.distanceTo(zeiger.position) * (nah ? 1.25 : .728) / innerHeight;
      if (!nah) zeiger.position.z -= groesse * 8;
      zeiger.scale.setScalar(groesse * 22);
    }
    halo.material.color.set(ich.schutz ? 0x52e9ff : 0xffef76);
    for (const [id, o] of figuren)
      if (!aktiv.has(id)) {
        sz.remove(o);
        figuren.delete(id);
      }
    // Tarnung, Gold und Kopien verraten dem Sucher nicht versehentlich den Standort.
    const sichtbar = s.effekte.filter(e=>gleich(e,folgt)).filter(e => e.id === ich.id || (!wartet &&
      ["treffer","fang","pfiff","scan","reingelegt","mut","tanz","gefangen","sahne","platsch","rutsch"].includes(e.a)));
    for (const e of sichtbar) {
      if (!["treffer", "fang", "pfiff", "scan", "tunnel"].includes(e.a)) continue;
      let o = effekte.get(e.uid);
      if (!o) {
        o = halo.clone(false);
        o.material = halo.material.clone();
        o.material.color.set(e.a === "treffer" ? 0xff323d : 0xa7fffb);
        effekte.set(e.uid, o);
        sz.add(o);
      }
      o.position.set(e.x, 0.095, e.z);
      o.scale.setScalar((1.12 - e.t) * (e.a === "scan" ? 12 : 3));
    }
    for (const [uid, o] of effekte)
      if (!sichtbar.some((e) => e.uid === uid)) {
        sz.remove(o);
        o.material.dispose();
        effekte.delete(uid);
      }
    partikel(s, t, folgt, sichtbar);
    extras(s, ich, folgt, t, menue);
    zeichneSpur(ich,leitweg);
    r.render(sz, cam);
  }
  // Die echte Pose berücksichtigen, auch beim Springen und auf dem Aussichtspunkt.
  zeichnen.figurBei=(x,y)=>{
    const rect=canvas.getBoundingClientRect();
    let beste=Infinity,id=null;
    for(const [k,o] of figuren){
      if(!o.visible)continue;
      const v=o.localToWorld(new T.Vector3(0,.72,0)).project(cam);
      if(Math.abs(v.z)>1)continue;
      const dx=x-rect.left-(v.x+1)*rect.width/2;
      const dy=y-rect.top-(1-v.y)*rect.height/2;
      const radius=Math.max(20,rect.height*cam.projectionMatrix.elements[5]*.27/cam.position.distanceTo(o.position));
      const abstand=Math.hypot(dx,dy*.82);
      if(abstand<radius&&abstand<beste){beste=abstand;id=k}
    }
    return id;
  };
  zeichnen.bodenpunkt=(x,y)=>{
    const rect=canvas.getBoundingClientRect();
    strahl.setFromCamera({x:2*(x-rect.left)/rect.width-1,y:1-2*(y-rect.top)/rect.height},cam);
    return strahl.ray.intersectPlane(new T.Plane(new T.Vector3(0,1,0),0),new T.Vector3());
  };
  zeichnen.vorschau = () => vorschau(r,zeichnen.masken);
  zeichnen.treffer = (x,z) => {
    const rect=canvas.getBoundingClientRect();
    strahl.setFromCamera({x:2*(x-rect.left)/rect.width-1,y:1-2*(z-rect.top)/rect.height},cam);
    const objekte=welt.children.filter(o=>o.visible && o.userData.masken);
    objekte.push(muenzen);
    for (const [id,o] of figuren) {
      const form=Number(o.name.split(",")[1]);
      if (form>=20 && form<=22) objekte.push(o);
    }
    const treffer=strahl.intersectObjects(objekte,true)[0];
    if (!treffer) return;
    if (treffer.object===muenzen) return 1000;
    if (treffer.instanceId!==undefined) return treffer.object.userData.masken[treffer.instanceId];
    let o=treffer.object;
    while(o.parent && o.parent!==sz) o=o.parent;
    return ({20:1003,21:1001,22:1002})[o.name.split(",")[1]];
  };
  return zeichnen;
}
