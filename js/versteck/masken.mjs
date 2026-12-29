// Die Nummern entstehen beim identischen Kartenaufbau auf beiden Handys.
// 0–19 sind die bisherigen Formen, 20–22 gehören zu den Party-Effekten.
const T = THREE;
export function garderobe(automatisch=new Map()) {
  const auswahl = new Map(), varianten = new Map();
  function merken(gruppe, ab, name, variante = name, nummer) {
    if (gruppe.children.length === ab) return;
    const teile = gruppe.children.slice(ab);
    if (!varianten.has(variante)) {
      if(nummer===undefined && !automatisch.has(variante))automatisch.set(variante,23+automatisch.size);
      const id=nummer??automatisch.get(variante);
      varianten.set(variante, id);
      auswahl.set(id, { name, teile });
    }
    const id = varianten.get(variante);
    for (const teil of teile) teil.traverse(o => {
      if (o.isMesh) o.userData.maske = id;
    });
    return id;
  }
  function abschliessen() {
    for (const eintrag of auswahl.values()) {
      const modell = new T.Group();
      for (const teil of eintrag.teile) {
        const kopie = teil.clone();
        teil.matrixWorld.decompose(kopie.position,kopie.quaternion,kopie.scale);
        modell.add(kopie);
      }
      delete eintrag.teile;
      const rahmen = new T.Box3().setFromObject(modell);
      const mitte = rahmen.getCenter(new T.Vector3());
      const mass = rahmen.getSize(new T.Vector3());
      // Große Kulissen verkleinern, winzige Requisiten sichtbar halten.
      const faktor = Math.min(1.7/mass.y, .91/Math.max(mass.x,mass.z),
        Math.max(1,.58/Math.max(mass.x,mass.y,mass.z)));
      modell.scale.setScalar(faktor);
      modell.position.set(-mitte.x,-rahmen.min.y,-mitte.z).multiplyScalar(faktor);
      eintrag.modell = modell;
    }
    return auswahl;
  }
  return { merken, abschliessen };
}

// Alle Vorschaubilder mit einem Renderdurchgang erzeugen, ohne weitere WebGL-Kontexte.
export function vorschau(renderer, auswahl) {
  if (auswahl.values().next().value?.bild) return;
  const spalten=5, zeilen=Math.ceil(auswahl.size/spalten), k=88;
  const szene=new T.Scene(), kamera=new T.OrthographicCamera(0,spalten*2,zeilen*2,0,.1,30);
  kamera.position.z=12;
  const licht=new T.DirectionalLight(0xffedcf,.69);
  licht.position.set(-3,6,5);
  szene.add(licht,new T.HemisphereLight(0xfff8fc,0xbd9cdc,.77));
  szene.background=new T.Color(0x17384b);
  let i=0;
  for (const eintrag of auswahl.values()) {
    const objekt=eintrag.modell.clone();
    const gruppe=new T.Group();
    gruppe.add(objekt);
    gruppe.rotation.set(.38,-.52,0);
    const box=new T.Box3().setFromObject(gruppe);
    const mass=box.getSize(new T.Vector3());
    const skala=1.76/Math.max(mass.x,mass.y);
    gruppe.scale.setScalar(skala);
    box.getCenter(gruppe.position).multiplyScalar(-skala);
    gruppe.position.x+=1+2*(i%spalten);
    gruppe.position.y+=1+2*Math.floor(i/spalten);
    szene.add(gruppe);
    i++;
  }
  const ziel=new T.WebGLRenderTarget(spalten*k,zeilen*k);
  const vorher=renderer.getRenderTarget();
  const daten=new Uint8Array(ziel.width*ziel.height*4);
  try {
    renderer.setRenderTarget(ziel);
    renderer.render(szene,kamera);
    renderer.readRenderTargetPixels(ziel,0,0,ziel.width,ziel.height,daten);
  } finally {
    renderer.setRenderTarget(vorher);
    ziel.dispose();
  }
  i=0;
  for(const eintrag of auswahl.values()) {
    const bild=document.createElement("canvas");
    bild.width=bild.height=k;
    const ctx=bild.getContext("2d"), pixel=ctx.createImageData(k,k);
    for(let y=0;y<k;y++) {
      const start=((Math.floor(i/spalten)*k+k-1-y)*ziel.width+(i%spalten)*k)*4;
      pixel.data.set(daten.subarray(start,start+k*4),y*k*4);
    }
    ctx.putImageData(pixel,0,0);
    eintrag.bild=bild;
    i++;
  }
}
